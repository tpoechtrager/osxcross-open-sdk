#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Symbols declared in a set of headers of one library.

usage: header_syms.py SDKROOT CLANG OUT [--flags "CLANG-FLAGS"] [--keep "PATH..."] [--archs "ARCH..."]
                      [--macos RELEASE] HEADER...
Declarations with hidden visibility are left out, and with --macos those that an availability
attribute introduces in a later release or makes unavailable on the platform (clang_scan.not_in_release).  Only declarations of the
HEADERs (compared by directory and name) are kept, and those of the
files that end in one of the --keep paths (headers that HEADER includes and
that cannot be included on their own, as lzma/*.h).  An error of clang in a header stops the script, because declarations
after it may be missing.
Output: lines "ARCH symbol" (ARCH: i386, x86_64 or arm64).
"""
import argparse
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python3 -I leaves it out
import clang_scan  # noqa: E402
import parallel  # noqa: E402
from clang_scan import exported_name, not_in_release, target_args  # noqa: E402


def file_of_nodes(nodes):
    """The file of each top-level node of clang's JSON dump.  The dump writes
    "file" only when it differs from the previous location it wrote
    (includedFrom does not count), so every location is followed in document
    order.  A declaration belongs to the file of its expansion location."""
    cur = [""]

    def walk(x):
        if isinstance(x, dict):
            if "file" in x and ("offset" in x or "line" in x or "col" in x):
                cur[0] = x["file"]
            for k, v in x.items():
                if k != "includedFrom":
                    walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)

    res = []
    for n in nodes:
        walk(n.get("loc", {}))
        res.append((n, cur[0]))
        walk(n)
    return res


def is_hidden(n):
    """visibility("hidden"), or declared inside #pragma GCC visibility push(hidden):
    the library does not export it (installapi leaves it out)."""
    return any(i.get("kind") == "VisibilityAttr" and i.get("visibility") == "hidden" for i in n.get("inner", []))


def include_name(path):
    """The directory and the name of a header as #include writes them (objc/message.h).  A header of a
    framework (X.framework/Headers/a.h) is X/a.h."""
    path = re.sub(r"/([^/]+)\.framework/(?:Versions/[^/]+/)?Headers/", r"/\1/", "/" + path)
    return "/".join(path.split("/")[-2:])


def is_class_definition(n):
    """An @interface with a superclass, protocols or members.  The dump shows a declaration
    "@class NSString;" with the same kind of node, but it says nothing about the library."""
    if n.get("kind") != "ObjCInterfaceDecl" or n.get("isImplicit") or not n.get("name"):
        return False
    return bool(int(n.get("super", {}).get("id", "0x0"), 16) or n.get("protocols") or
                any(not i.get("kind", "").endswith("Attr") for i in n.get("inner", [])))


def scan(sdk, clang, flags, hdrs, arch, src, release, keep=()):
    # (a header without a directory, such as lzma.h, is compared by its name only)
    names_only = {h for h in hdrs if "/" not in h}
    with_dir = {include_name(h) for h in hdrs if "/" in h}
    tails = tuple("/" + k for k in keep)
    cmd = target_args(clang, arch, release) + ["-isysroot", sdk, "-fsyntax-only", "-D_DARWIN_C_SOURCE"] + shlex.split(flags) + [src]
    r = subprocess.run([clang] + cmd + ["-Xclang", "-ast-dump=json"], capture_output=True, text=True)
    if r.returncode != 0:
        # an error in a header can drop declarations silently: stop
        sys.exit("header_syms.py: clang failed for %s (%s):\n%s" % (arch, ", ".join(hdrs), r.stderr[:3000]))
    nodes = json.loads(r.stdout)["inner"]
    absent = not_in_release(clang, cmd, nodes, release)
    names = set()
    for (n, nfile), gone in zip(file_of_nodes(nodes), absent):
        if os.path.basename(nfile) not in names_only and include_name(nfile) not in with_dir and not (tails and nfile.endswith(tails)):
            continue
        if is_hidden(n) or gone:
            continue
        name = exported_name(n)
        if name:
            names.add(name)
        elif is_class_definition(n):
            names.add("_OBJC_CLASS_$_" + n["name"])
    return names


def main(argv):
    p = argparse.ArgumentParser(prog="header_syms.py", description="The symbols that headers declare.")
    p.add_argument("sdk")
    p.add_argument("clang")
    p.add_argument("out")
    p.add_argument("--flags", default="", help="clang flags (one argument, split like a shell)")
    p.add_argument("--keep", default="", help="more headers whose declarations count (paths, split at spaces)")
    p.add_argument("--archs", required=True, help="the architectures (split at spaces)")
    p.add_argument("--os", default="macos", choices=clang_scan.OS_CHOICES,
                   help="the platform of the scan (the release is then the version of that platform)")
    p.add_argument("--macos", required=True, help="the macOS release of the SDK: the target of the scan "
                   "(clang_scan.scan_target); a declaration that its availability attribute introduces in a later "
                   "release is left out")
    p.add_argument("headers", nargs="+")
    a = p.parse_args(argv[1:])
    clang_scan.configure(a.os)
    with tempfile.TemporaryDirectory() as td:
        ext = ".m" if "objective-c" in a.flags else ".c"
        src = os.path.join(td, "a" + ext)
        with open(src, "w") as f:
            f.write("".join("#include <%s>\n" % h for h in a.headers))
        archs = a.archs.split()
        # (the directory with the headers that clang lacks is made once, by this process, which also removes it)
        for arch in archs:
            target_args(a.clang, arch, a.macos)
        results = parallel.fork_map(
            lambda arch: scan(a.sdk, a.clang, a.flags, a.headers, arch, src, a.macos, a.keep.split()), archs)
        with open(a.out, "w") as f:
            for arch, names in zip(archs, results):
                for m in sorted(names):
                    f.write("%s %s\n" % (arch, m))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
