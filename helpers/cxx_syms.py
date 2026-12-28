#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Symbol lists for libc++.1 and libc++abi from LLVM's ABI lists.

usage: cxx_syms.py LLVM_PROJECT OUTDIR
writes OUTDIR/libcxx.syms, OUTDIR/libcxxabi.syms, OUTDIR/libcxxabi-reexported.syms
(the symbols of libc++abi that libc++ re-exports) and OUTDIR/libcxxabi-weak.syms
(those of libc++abi that are weak definitions), lines "<arch> <symbol>"
"""
import argparse
import ast
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python3 -I leaves it out
from data_files import read_symbols  # noqa: E402

# the ABI list of each architecture (libcxx/lib/abi/<target>.libcxxabi.v1.stable.exceptions.nonew.abilist)
ABI_TARGET = {"x86_64": "x86_64-apple-darwin", "arm64": "arm64-apple-darwin"}
# (no list for i386, arm64_32 and 32-bit ARM: cxx_derived_syms.py derives them from these)
REFERENCE = {"i386": "x86_64", "arm64_32": "arm64", "armv6": "arm64", "armv7": "arm64", "armv7s": "arm64", "armv7k": "arm64"}
# the architectures whose exceptions use setjmp and longjmp: their personality is that of personality-sjlj.exp
# (libcxxabi/src/CMakeLists.txt); armv7k uses DWARF unwinding
SJLJ = ("armv6", "armv7", "armv7s")


def abilist(root, arch):
    """The defined symbols of the ABI list of ARCH (x86_64 or arm64)"""
    syms = set()
    path = os.path.join(root, "libcxx/lib/abi", ABI_TARGET[arch] + ".libcxxabi.v1.stable.exceptions.nonew.abilist")
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            d = ast.literal_eval(line)
            if d.get("is_defined"):
                syms.add(d["name"])
    return syms


def exp(root, fn):
    """The names of an export list (no patterns)"""
    s = set()
    with open(os.path.join(root, fn)) as f:
        for line in f:
            line = line.split("#")[0].strip()
            if line and "*" not in line:
                s.add(line)
    return s


def abi_exports(root):
    """(the exports of libc++abi, those that libc++ does not re-export)"""
    # libc++abi's export lists: LLVM 16 to 18 and 19 and later (the lists were
    # split up and renamed)
    if os.path.exists(os.path.join(root, "libcxxabi/lib/cxxabiv1.exp")):
        names = ("cxxabiv1", "fundamental-types", "itanium-base", "std-misc", "new-delete",
                 "std-exceptions", "itanium-exceptions", "personality-v0")
        files = ["libcxxabi/lib/%s.exp" % n for n in names]
    else:
        files = ["libcxxabi/lib/itanium-base.exp", "libcxxabi/lib/new-delete.exp",
                 "libcxxabi/lib/exceptions.exp", "libcxxabi/lib/personality-v0.exp",
                 "libcxx/lib/libc++abi.exp"]
    abiexp = set()
    for fn in files:
        abiexp |= exp(root, fn)
    # exported by libc++abi, but not re-exported by libc++
    nre = "libcxxabi/lib/symbols-not-reexported.exp"
    extra_abi = exp(root, nre) if os.path.exists(os.path.join(root, nre)) else set()
    return abiexp, extra_abi


def main(argv):
    p = argparse.ArgumentParser(prog="cxx_syms.py", description="The symbols of libc++ and libc++abi.")
    p.add_argument("llvm_project")
    p.add_argument("outdir")
    p.add_argument("--archs", required=True, help="the architectures (split at spaces)")
    p.add_argument("--abi-filter", help="a list of names (data/symbols/libcxx-abi-*.txt): only those of libc++ stay")
    # (i386, arm64_32 and 32-bit ARM only: cxx_derived_syms.py compiles libcxx/src with them)
    p.add_argument("--stage", help="the stage with the headers")
    p.add_argument("--clang")
    p.add_argument("--target-version", help="the macOS release of the SDK")
    p.add_argument("--target", action="append", default=[], metavar="ARCH=TRIPLE",
                   help="the clang target of an architecture that is derived and of its reference architecture")
    a = p.parse_args(argv[1:])
    # the libc++ of the macOS release has only the names of the filter (the list of an LLVM release of its time)
    keep = set(read_symbols(a.abi_filter)) if a.abi_filter else None
    root, out = a.llvm_project, a.outdir
    archs = a.archs.split()
    cxx = {}
    for arch in archs:
        if arch in REFERENCE:
            import cxx_derived_syms
            ref = REFERENCE[arch]
            targets = dict(t.split("=", 1) for t in a.target)
            for x in (arch, ref):
                targets.setdefault(x, "%s-apple-macosx%s" % (x, a.target_version))
            cxx[arch] = cxx_derived_syms.derive(root, a.stage, a.clang, arch, targets[arch], ref, targets[ref], keep,
                                                "x86_64" if ref == "arm64" else None)
        else:
            cxx[arch] = {n for n in abilist(root, arch) if keep is None or n in keep}
    abiexp, extra_abi = abi_exports(root)
    exps = {}
    for arch in archs:
        exps[arch] = abiexp
        if arch in SJLJ:
            exps[arch] = (abiexp - exp(root, "libcxxabi/lib/personality-v0.exp")) | exp(root, "libcxxabi/lib/personality-sjlj.exp")
    with open(os.path.join(out, "libcxx.syms"), "w") as f:
        for arch in archs:
            for s in sorted(cxx[arch] - exps[arch] - abiexp):
                f.write("%s %s\n" % (arch, s))
    with open(os.path.join(out, "libcxxabi.syms"), "w") as f:
        for arch in archs:
            for s in sorted(exps[arch] | extra_abi):
                f.write("%s %s\n" % (arch, s))
    # libc++ re-exports the export lists of libc++abi, not the names of
    # symbols-not-reexported.exp (libcxxabi/src/CMakeLists.txt: reexport_symbols, export_symbols)
    with open(os.path.join(out, "libcxxabi-reexported.syms"), "w") as f:
        for arch in archs:
            for s in sorted(exps[arch]):
                f.write("%s %s\n" % (arch, s))
    # the operators new and delete: weak definitions (libcxxabi/src/stdlib_new_delete.cpp),
    # so that a program can replace them for every library of the process
    with open(os.path.join(out, "libcxxabi-weak.syms"), "w") as f:
        for arch in archs:
            for s in sorted(exp(root, "libcxxabi/lib/new-delete.exp")):
                f.write("%s %s\n" % (arch, s))
    print("libc++ %s symbols, libc++abi %d" % ("/".join(str(len(cxx[a] - abiexp)) for a in archs), len(abiexp)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
