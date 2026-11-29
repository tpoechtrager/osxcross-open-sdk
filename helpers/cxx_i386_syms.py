#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""The exported symbols of libc++ for i386.

usage: cxx_i386_syms.py LLVM_PROJECT STAGE CLANG TARGET_VERSION OUT
(also a module: cxx_syms.py calls derive())

LLVM has ABI lists for x86_64 and arm64 Apple targets but none for i386.  The
list is derived: libcxx/src is compiled for x86_64 and for i386 (same clang,
same headers of the stage), the external symbols of both are compared, and

    i386 = (x86_64 ABI list  minus  symbols that only the x86_64 build defines)
         + (symbols that only the i386 build defines)

so a name that mentions a type of different width (ptrdiff_t, streamsize: "l"
on x86_64, "i" on i386) comes from the i386 build, every other name from the
list.  The sources are compiled as the dylib is built (hidden visibility, as in
libcxx/CMakeLists.txt, so that only the exported names count; the "private external"
symbols are left out).  The names of the debug-mode database (__libcpp_db...) are
not taken from the i386 build: the ABI list has none of them.
OUT gets one Mach-O name per line.
"""
import ast
import re
import concurrent.futures
import os
import shutil
import subprocess
import sys
import tempfile


def sources(root):
    """the .cpp files of libcxx/src (without support/, the files that the others include)"""
    src = os.path.join(root, "libcxx", "src")
    files = []
    for d, dirs, fs in os.walk(src):
        dirs[:] = [x for x in dirs if x != "support"]
        files += [os.path.join(d, f) for f in fs if f.endswith(".cpp")]
    return sorted(files)


def compile_all(clang, root, stage, arch, ver, outdir, files, may_fail):
    """Compile FILES for ARCH; {source: object}.  A file that fails is an error, unless MAY_FAIL(source) says
    that it may fail (then it has no object)."""
    src = os.path.join(root, "libcxx", "src")

    def one(f):
        o = os.path.join(outdir, os.path.relpath(f, src).replace("/", "_") + ".o")
        # (-faligned-allocation: Clang refuses aligned allocation for a target before macOS 10.13, as libc++ uses it)
        r = subprocess.run([clang, "-target", "%s-apple-macosx%s" % (arch, ver), "-isysroot", stage, "-std=c++20",
                            "-nostdinc++", "-I" + src, "-isystem", os.path.join(stage, "usr/include/c++/v1"),
                            "-I" + os.path.join(root, "libcxxabi/include"), "-D_LIBCPP_BUILDING_LIBRARY",
                            "-DLIBCXX_BUILDING_LIBCXXABI", "-D_LIBCPP_HAS_NO_PRAGMA_SYSTEM_HEADER",
                            "-faligned-allocation", "-fvisibility=hidden", "-fvisibility-inlines-hidden", "-O1", "-w",
                            "-c", f, "-o", o], capture_output=True, text=True)
        if r.returncode != 0:
            if may_fail(f):
                return f, None
            sys.exit("cxx_i386_syms.py: %s for %s: %s" % (f, arch, r.stderr[-1000:]))
        return f, o
    with concurrent.futures.ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as ex:
        return {f: o for f, o in ex.map(one, files) if o}


def in_filesystem(f):
    """(the sources of <filesystem> need the *at functions of macOS 10.10 and later: for an older target they do
    not compile, and the names stay as the x86_64 list has them)"""
    return os.sep + "filesystem" + os.sep in f


def find_nm(clang):
    """llvm-nm next to CLANG, else the one of the PATH"""
    nm = os.path.join(os.path.dirname(clang), "llvm-nm")
    if os.path.exists(nm):
        return nm
    nm = shutil.which("llvm-nm")
    if nm is None:
        sys.exit("cxx_i386_syms.py: llvm-nm is needed for the libc++ symbols of i386 (next to %s or in the PATH)" % clang)
    return nm


def defined(nm, objs):
    """The names that the objects export (not the private externals: hidden, as the inline functions are)."""
    out = set()
    for o in objs:
        r = subprocess.run([nm, "-m", "-g", "--defined-only", o], capture_output=True, text=True)
        if r.returncode != 0 and "no symbols" not in r.stderr:
            sys.exit("cxx_i386_syms.py: llvm-nm failed on %s: %s" % (o, r.stderr[-500:]))
        for l in r.stdout.splitlines():
            if " external " in l and "private external" not in l:
                out.add(l.split()[-1])
    return out


def pair_key(name):
    """The name without the letters of the types that differ in width (long l, unsigned long m, int i, j; long long x, y) and
    without the numbers of substitutions"""
    return re.sub(r"[lmijxy]", "#", re.sub(r"S[0-9A-Z]*_", "S_", name))


def derive(root, stage, clang, ver, keep=None):
    """The set of Mach-O names of libc++ for i386 (see the top of the file).  KEEP (a set of names of x86_64, or None):
    the names that the library of the macOS release has; an i386 name stays if its x86_64 name is in KEEP (the
    names are paired by object file and by the name without its type letters; a name without a partner stays)."""
    nm = find_nm(clang)
    abi = set()
    with open(os.path.join(root, "libcxx/lib/abi/x86_64-apple-darwin.libcxxabi.v1.stable.exceptions.nonew.abilist")) as f:
        for line in f:
            if line.strip():
                d = ast.literal_eval(line.strip())
                if d.get("is_defined"):
                    abi.add(d["name"])
    with tempfile.TemporaryDirectory() as td:
        sets = {}      # arch: {object file name: set of names}
        files = sources(root)
        # i386 compiles what compiles for x86_64, and every file of it must compile: only a file that does not
        # compile for x86_64 either is left out
        for arch, may_fail in (("x86_64", in_filesystem), ("i386", lambda f: False)):
            d = os.path.join(td, arch)
            os.mkdir(d)
            objs = compile_all(clang, root, stage, arch, ver, d, files, may_fail)
            sets[arch] = {os.path.basename(o): defined(nm, [o]) for o in objs.values()}
            files = sorted(objs)
    X = set().union(*sets["x86_64"].values())
    I = set().union(*sets["i386"].values())
    only_i386 = {n for n in I - X if "__libcpp_db" not in n}
    res = (abi - (X - I)) | only_i386
    if keep is not None:
        # the names that are the same for both architectures: in KEEP or not
        same = res - only_i386
        res = {n for n in same if n in keep}
        # the names that only i386 has: by the partner of x86_64 in the same object
        for o, io in sets["i386"].items():
            xo = sets["x86_64"].get(o, set())
            partner = {}
            for n in xo - io:
                partner.setdefault(pair_key(n), []).append(n)
            for n in (io - xo) & only_i386:
                ps = partner.get(pair_key(n))
                if ps is None or len(ps) != 1 or ps[0] in keep:
                    res.add(n)
    return res


if __name__ == "__main__":
    with open(sys.argv[5], "w") as f:
        f.write("".join(n + "\n" for n in sorted(derive(*sys.argv[1:5]))))
