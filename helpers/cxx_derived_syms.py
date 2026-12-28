#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""The exported symbols of libc++ for an architecture without an ABI list of LLVM.

(a module: cxx_syms.py calls derive())

LLVM has ABI lists for x86_64 and arm64 Apple targets, but none for i386,
arm64_32 or 32-bit ARM.  The list is derived from that of a reference
architecture (i386 from x86_64, the others from arm64): libcxx/src is compiled
for both (same clang, same headers of the stage), the external symbols of both
are compared, and

    list = (ABI list of the reference  minus  symbols that only the reference build defines)
         + (symbols that only the build of the architecture defines)

So a name that mentions a type of another width (ptrdiff_t, streamsize: "l" on
x86_64, "i" on i386 and armv7; long long: "x" on arm64_32 where arm64 has "l")
comes from the build of the architecture, every other name from the list.  The
sources are compiled as the dylib is built (hidden visibility, as in
libcxx/CMakeLists.txt, so that only the exported names count; the "private
external" symbols are left out).  The names of the debug-mode database
(__libcpp_db...) are not taken from the build of the architecture: the ABI
lists have none of them.
"""
import ast
import re
import concurrent.futures
import os
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python3 -I leaves it out
import parallel  # noqa: E402

# the last line of Clang after compile errors
ERROR_COUNT = re.compile(r"^(?:\d+ warnings? and )?\d+ errors? generated\.$", re.M)


def cxx_standard(root):
    """c++23 for the sources of a libc++ with std::expected (libc++ 17 and later), else c++20"""
    return "c++23" if os.path.exists(os.path.join(root, "libcxx", "src", "expected.cpp")) else "c++20"


def sources(root):
    """the .cpp files of libcxx/src (without support/, the files that the others include; for c++23 also without
    experimental/ and pstl/, which are not part of the dylib)"""
    src = os.path.join(root, "libcxx", "src")
    skip = ("support",) if cxx_standard(root) == "c++20" else ("support", "experimental", "pstl")
    files = []
    for d, dirs, fs in os.walk(src):
        dirs[:] = [x for x in dirs if x not in skip]
        files += [os.path.join(d, f) for f in fs if f.endswith(".cpp")]
    return sorted(files)


def compile_all(clang, root, stage, target, outdir, files, may_fail):
    """Compile FILES for TARGET; {source: object}.  A file that fails is an error, unless MAY_FAIL(source) says
    that it may fail and it has compile errors (then it has no object).  A crash or a kill of the compiler is
    always an error."""
    src = os.path.join(root, "libcxx", "src")

    def one(f):
        o = os.path.join(outdir, os.path.relpath(f, src).replace("/", "_") + ".o")
        # (-faligned-allocation: Clang refuses aligned allocation for a target before macOS 10.13, as libc++ uses it)
        r = subprocess.run([clang, "-target", target, "-isysroot", stage, "-std=" + cxx_standard(root),
                            "-nostdinc++", "-I" + src, "-isystem", os.path.join(stage, "usr/include/c++/v1"),
                            "-I" + os.path.join(root, "libcxxabi/include"), "-I" + os.path.join(root, "libc"),
                            "-D_LIBCPP_BUILDING_LIBRARY",
                            "-DLIBCXX_BUILDING_LIBCXXABI", "-D_LIBCPP_HAS_NO_PRAGMA_SYSTEM_HEADER",
                            "-faligned-allocation", "-fvisibility=hidden", "-fvisibility-inlines-hidden", "-O1", "-w",
                            "-c", f, "-o", o], capture_output=True, text=True)
        if r.returncode != 0:
            # (some releases of Clang return 1 for a crash too, but then they print no count of errors)
            if r.returncode == 1 and ERROR_COUNT.search(r.stderr) and may_fail(f):
                return f, None
            sys.exit("cxx_derived_syms.py: %s for %s (status %d): %s" % (f, target, r.returncode, r.stderr[-1000:]))
        return f, o
    with concurrent.futures.ThreadPoolExecutor(max_workers=parallel.cpus()) as ex:
        return {f: o for f, o in ex.map(one, files) if o}


def in_filesystem(f):
    """(the sources of <filesystem> need the *at functions of macOS 10.10 and later: for an older target of the
    reference architecture they do not compile, and their names stay as its ABI list has them)"""
    return os.sep + "filesystem" + os.sep in f


def find_nm(clang):
    """llvm-nm next to CLANG, else the one of the PATH"""
    nm = os.path.join(os.path.dirname(clang), "llvm-nm")
    if os.path.exists(nm):
        return nm
    nm = shutil.which("llvm-nm")
    if nm is None:
        sys.exit("cxx_derived_syms.py: llvm-nm is needed for the libc++ symbols of i386, arm64_32 and 32-bit ARM "
                 "(next to %s or in the PATH)" % clang)
    return nm


def defined(nm, objs):
    """The names that the objects export (not the private externals: hidden, as the inline functions are)."""
    out = set()
    for o in objs:
        r = subprocess.run([nm, "-m", "-g", "--defined-only", o], capture_output=True, text=True)
        if r.returncode != 0 and "no symbols" not in r.stderr:
            sys.exit("cxx_derived_syms.py: llvm-nm failed on %s: %s" % (o, r.stderr[-500:]))
        for l in r.stdout.splitlines():
            if " external " in l and "private external" not in l:
                out.add(l.split()[-1])
    return out


def pair_key(name):
    """The name without the letters of the types that differ in width (long l, unsigned long m, int i, j; long long x, y) and
    without the numbers of substitutions"""
    return re.sub(r"[lmijxy]", "#", re.sub(r"S[0-9A-Z]*_", "S_", name))


def abilist(root, arch):
    """The defined symbols of the ABI list of ARCH (x86_64 or arm64)"""
    abi = set()
    with open(os.path.join(root, "libcxx/lib/abi", arch + "-apple-darwin.libcxxabi.v1.stable.exceptions.nonew.abilist")) as f:
        for line in f:
            if line.strip():
                d = ast.literal_eval(line.strip())
                if d.get("is_defined"):
                    abi.add(d["name"])
    return abi


def derive(root, stage, clang, arch, target, ref_arch, ref_target, keep=None, typeinfo_list=None):
    """The set of Mach-O names of libc++ for ARCH (see the top of the file).

    TARGET and REF_TARGET are the clang targets of the two builds, REF_ARCH the architecture whose ABI list is the
    base (x86_64 or arm64).  KEEP (a set of names of the reference, or None): the names that the library of the
    macOS release has; a name of ARCH stays if the name of the reference is in KEEP (the names are paired by object
    file and by the name without its type letters; a name without a partner stays).  TYPEINFO_LIST (x86_64 or
    None): arm64 hides type information, ARCH may not; a type information name that only ARCH has stays only if
    the ABI list of TYPEINFO_LIST has it, which hides none either."""
    nm = find_nm(clang)
    abi = abilist(root, ref_arch)
    with tempfile.TemporaryDirectory() as td:
        sets = {}      # reference and arch: {object file name: set of names}
        files = sources(root)
        # ARCH compiles what compiles for the reference, and every file of it must compile: only a file that does not
        # compile for the reference either is left out
        for a, tg, may_fail in ((ref_arch, ref_target, in_filesystem), (arch, target, lambda f: False)):
            d = os.path.join(td, a)
            os.mkdir(d)
            objs = compile_all(clang, root, stage, tg, d, files, may_fail)
            sets[a] = {os.path.basename(o): defined(nm, [o]) for o in objs.values()}
            files = sorted(objs)
    X = set().union(*sets[ref_arch].values())
    I = set().union(*sets[arch].values())
    only = {n for n in I - X if "__libcpp_db" not in n}
    if typeinfo_list is not None:
        listed = abilist(root, typeinfo_list)
        only = {n for n in only if not n.startswith(("__ZTI", "__ZTS")) or n in listed}
    res = (abi - (X - I)) | only
    if keep is not None:
        # the names that are the same for both architectures: in KEEP or not
        same = res - only
        res = {n for n in same if n in keep}
        # the names that only ARCH has: by the partner of the reference in the same object
        for o, io in sets[arch].items():
            xo = sets[ref_arch].get(o, set())
            partner = {}
            for n in xo - io:
                partner.setdefault(pair_key(n), []).append(n)
            for n in (io - xo) & only:
                ps = partner.get(pair_key(n))
                if ps is None or len(ps) != 1 or ps[0] in keep:
                    res.add(n)
    return res

