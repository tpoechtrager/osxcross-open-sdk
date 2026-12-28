#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Derive the exported symbol list of libSystem from the installed headers.

usage: libsystem_syms.py SDKROOT CLANG OUTFILE SRCDIR --archs "ARCH..." --macos RELEASE
                      --exclude FILE [--errors FILE] [--syscalls FILE]
Runs clang's AST dump (JSON) over one translation unit per architecture that
includes the userland headers, and records every external function/variable
declaration (honouring asm labels such as _stat$INODE64).  --exclude is the
symbol list of data/symbols/ that is taken out, --errors gets the errors of
clang (default: standard error), --syscalls the system call stubs
("ARCH symbol" lines of syscall_syms.py).
--macos is the release of the SDK (the target of the scan: clang_scan.scan_target).
Output: lines "ARCH symbol" (ARCH: one of --archs, the architectures of the release).
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python3 -I leaves it out
import clang_scan  # noqa: E402
import parallel  # noqa: E402
from clang_scan import exported_name, target_args  # noqa: E402
from data_files import lines, read_symbols  # noqa: E402

SKIP_DIRS = {"c++", "kern", "vfs", "miscfs", "nfs", "pexpert", "default_pager", "device", "corpses",
             "atm", "bank", "security", "netkey", "i386", "arm", "arm64", "machine", "objc",
             "architecture", "mach_debug", "sys/_types", "_types", "secure",
             "mach/i386", "mach/arm", "mach/machine", "libkern/i386", "libkern/arm", "libkern/machine",
             "mach-o/x86_64", "mach-o/arm", "mach-o/arm64", "mach-o/i386"}
SKIP_FILES = {"sys/ubc.h", "servers/key_defs.h", "rpcsvc/yp_prot.h", "nlist.h", "sys/_posix_availability.h", "sys/_symbol_aliasing.h", "string_x86.h", "pexpert/pexpert.h",
              "sys/dtrace_impl.h", "mach/mach_eventlink.h", "libkern/OSTypes.h",
              "dispatch/dispatch_swift_shims.h", "netinet6/in6.h", "netinet6/nd6.h", "mpool.h",
              # libresolv.9.dylib, not libSystem: its own stub (step stubs, libresolv/xcodescripts/links.sh)
              "resolv.h", "nameser.h", "arpa/nameser.h", "dns.h", "dns_util.h",
              # the introspection variant of libdispatch (INSTALL_PATH /usr/lib/system/introspection in
              # libdispatch/xcodeconfig/libdispatch-introspection.xcconfig), not libdispatch itself
              "dispatch/introspection.h"}

# A public header that is evidence all the same: libsyscall/mach/mach_traps.s makes the system call stubs of Mach
# from its list of kernel_trap() lines
SOURCE_HEADERS = {"mach/syscall_sw.h"}

MODES = [[], ["-D_DARWIN_C_SOURCE", "-D_USE_EXTENDED_LOCALES_"], ["-D_DARWIN_C_SOURCE"], ["-D_POSIX_C_SOURCE=200809L"], ["-D_XOPEN_SOURCE=700"]]

# The legacy symbols of x86_64 (_select, _opendir, _glob, ...): Libc and
# Libsyscall build a "legacy" variant of the functions with the macros
# below (Libc/xcodescripts/variants.xcconfig, VARIANT_LEGACY_MACROS).  Their
# names are the plain ones that headers give without UNIX03 and 64-bit
# inodes; configure scripts probe for them.  arm64 has no such variant (its
# headers give the plain names already).
LEGACY_MODE = ["-U__DARWIN_UNIX03", "-D__DARWIN_UNIX03=0", "-U__DARWIN_64_BIT_INO_T", "-D__DARWIN_64_BIT_INO_T=0"]

# i386 (macOS 10.13) has a fourth variant: POSIX 2003 behaviour with 32-bit inode numbers (opendir$UNIX2003 next to
# opendir$INODE64$UNIX2003).  sys/cdefs.h of xnu and Libc's headers select it with _DARWIN_NO_64_BIT_INODE
# (__DARWIN_64_BIT_INO_T is then 0 while __DARWIN_UNIX03 stays 1).
I386_MODE = ["-D_DARWIN_NO_64_BIT_INODE"]

# --- evidence: a declared symbol must be mentioned in userland sources --------
USERLAND = ["Libc", "libpthread", "libplatform", "libmalloc", "Libinfo", "libdispatch", "libresolv", "Libnotify",
            "copyfile", "removefile", "Libm", "dyld", "libunwind", "syslog", "Libsystem", "libclosure",
            "architecture", "cctools/libmacho", "xnu/libsyscall", "xnu/osfmk/mach",
            "xnu/libkern/os", "xnu/libkern/libkern/OSAtomic.h"]
EXT = (".c", ".m", ".mm", ".s", ".S", ".defs", ".map", ".list", ".aliases", ".master", ".exp", ".cpp", ".cxx", ".y", ".l", ".h")
TOKEN = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
COL0 = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)\(", re.M)

# ctype/wctype/byte-order helpers are inline in the headers.  Libc's
# locale/isctype.c and iswctype.c ask the headers for extern versions of the
# inline functions, net/byteorder.3 names htonl, htons, ntohl and ntohs.  The
# pattern is a heuristic chosen by the generator: a text search does not find
# names that macros make, and not every match has a definition shown there.
HELPER = re.compile(r"__maskrune(_l)?|(isw?|tow?)[a-z]+|digittoint|ishexnumber|isnumber|isspecial|isideogram|isphonogram|isrune|(hton|ntoh)[sl]")

ALIAS_FILES = ["Libc/xcodescripts/alias.list", "libpthread/xcodescripts/pthread.aliases",
               "libplatform/xcodeconfig/libplatform.aliases", "libdispatch/xcodeconfig/libdispatch.aliases"]


def header_list(sdk):
    """The headers of usr/include that are scanned.  Only the headers of the
    step "headers" (the list is made there): headers of libraries that later
    steps install must not change the symbols of libSystem when the step runs
    again."""
    inc = os.path.join(sdk, "usr/include")
    listfile = os.path.join(sdk, "work", "headers.list")
    only = None
    if os.path.exists(listfile):
        with open(listfile) as f:
            only = set(f.read().split("\n"))
    hdrs = []
    for root, dirs, files in os.walk(inc):
        rel = os.path.relpath(root, inc)
        if rel == ".":
            rel = ""
        if any(rel == d or rel.startswith(d + "/") for d in SKIP_DIRS):
            continue
        for f in files:
            if not f.endswith(".h"):
                continue
            p = os.path.join(rel, f)
            if only is not None and p not in only:
                continue
            if p in SKIP_FILES or "private" in f:
                continue
            hdrs.append(p)
    hdrs.sort()
    return hdrs


def modes(arch):
    """the modes in which the headers are read for ARCH"""
    return MODES + ([LEGACY_MODE] if arch in ("x86_64", "i386") else []) + ([I386_MODE] if arch == "i386" else [])


def symbols(sdk, clang, hdrs, archs, release, errfile, newer=None):
    """{arch: (exported names, names of static or inline functions)} of all modes of every architecture of ARCHS,
    without the names that a header makes unavailable on the platform.  The scans run at the same time (parallel.py);
    the errors of clang and NEWER are added in the order of the architectures and modes."""
    # (the directory with the headers that clang lacks is made once, by this process, which also removes it)
    for arch in archs:
        clang_scan.target_args(clang, arch, release)
    scans = [(arch, mode) for arch in archs for mode in modes(arch)]
    results = parallel.fork_map(
        lambda scan: symbols_mode(sdk, clang, hdrs, scan[0], release, scan[1], newer is not None and not scan[1]), scans)
    res = {arch: (set(), set(), set()) for arch in archs}
    for (arch, _), (syms, inl, absent, later, errors) in zip(scans, results):
        for have, more in zip(res[arch], (syms, inl, absent)):
            have |= more
        if newer is not None:
            newer |= later
        errfile.write(errors)
    return {arch: (syms - absent, inl) for arch, (syms, inl, absent) in res.items()}


def symbols_mode(sdk, clang, hdrs, arch, release, mode, want_newer):
    """(exported names, static or inline names, unavailable names, names newer than RELEASE if WANT_NEWER, errors
    of clang) of one scan"""
    syms = set()
    inl = set()
    absent = set()
    later = set()
    with tempfile.TemporaryDirectory() as td:
        src = os.path.join(td, "all.c")
        with open(src, "w") as f:
            f.write("#include <sys/cdefs.h>\n#include <stdio.h>\n#include <stdlib.h>\n#include <stddef.h>\n#include <stdint.h>\n"
                    "#include <sys/types.h>\n#include <sys/socket.h>\n#include <netinet/in.h>\n#include <pthread.h>\n"
                    "#include <mach/mach.h>\n#include <unistd.h>\n#include <dispatch/dispatch.h>\n")
            for h in hdrs:
                f.write('#if __has_include(<%s>)\n#include <%s>\n#endif\n' % (h, h))
        cmd = [clang] + target_args(clang, arch, release) + ["-isysroot", sdk, "-fsyntax-only"] + mode + [
            "-fno-color-diagnostics", "-ferror-limit=0"]
        r = subprocess.run(cmd + ["-Xclang", "-ast-dump=json", src], capture_output=True, text=True)
        errors = "".join(l[:300] + "\n" for l in r.stderr.splitlines() if "error:" in l)
        try:
            d = json.loads(r.stdout)
        except ValueError:
            sys.exit("libsystem_syms.py: clang gave no AST for %s" % arch)
        if want_newer or clang_scan.SCAN_OS != "macos":
            t = subprocess.run(cmd + ["-Xclang", "-ast-dump", src], capture_output=True, text=True)
            intro = clang_scan.macos_introduced(t.stdout)
            if len(intro) != len(d["inner"]):
                sys.exit("libsystem_syms.py: the text AST dump has %d top-level nodes, the JSON dump %d"
                         % (len(intro), len(d["inner"])))
            absent.update(exported_name(n) for n, u in zip(d["inner"], clang_scan.unavailable(t.stdout)) if u and exported_name(n))
        if want_newer:
            # the names that an availability attribute introduces after the release (cut_syms.py takes them out)
            rel = clang_scan.release_key(release)
            later.update(exported_name(n) for n, v in zip(d["inner"], intro) if v is not None and v > rel and exported_name(n))
    for n in d["inner"]:
        m = exported_name(n)
        if m:
            syms.add(m)
        elif n.get("kind") == "FunctionDecl" and not n.get("isImplicit") and n.get("name") \
                and (n.get("storageClass") == "static" or n.get("inline")):
            inl.add(n["name"])
    return syms, inl, absent, later, errors


def is_public_header(path, public):
    """Does the header PATH of the sources end in the directory and name of an installed one (PUBLIC)?"""
    parts = path.split(os.sep)
    return parts[-1] in public or "/".join(parts[-2:]) in public


def corpus_of(srcdir, public):
    """(every name in the userland sources without the headers PUBLIC of the SDK, names defined at the start of
    a line in files that are not headers).  A public header declares a name; that is no evidence that a library
    defines it."""
    corpus = set()
    defs0 = set()
    for u in USERLAND:
        base = os.path.join(srcdir, u)
        paths = []
        if os.path.isfile(base):
            paths = [base]
        else:
            for root, dirs, files in os.walk(base):
                dirs[:] = [d for d in dirs if d not in (".git", "tests", "test", "man")]
                for fn in files:
                    if fn.endswith(EXT):
                        if u == "xnu/osfmk/mach" and not fn.endswith((".defs", ".h")):
                            continue
                        paths.append(os.path.join(root, fn))
        for pth in paths:
            if pth.endswith(".h") and is_public_header(pth, public) and \
                    "/".join(pth.split(os.sep)[-2:]) not in SOURCE_HEADERS:
                continue
            try:
                with open(pth, errors="replace") as f:
                    txt = f.read()
                corpus.update(TOKEN.findall(txt))
                if not pth.endswith(".h"):
                    defs0.update(COL0.findall(txt))
            except OSError:
                pass
    return corpus, defs0


def has_evidence(sym, corpus):
    n = sym[1:] if sym.startswith("_") else sym
    return n.split("$")[0] in corpus or sym.split("$")[0] in corpus


def alias_pairs(srcdir):
    """alias files: '<symbol> <alias>' per line"""
    res = []
    for fn in ALIAS_FILES:
        # (a file of a project that the release does not have, or that did not have it yet, is skipped)
        if not os.path.exists(os.path.join(srcdir, fn)):
            continue
        with open(os.path.join(srcdir, fn)) as f:
            for l in f:
                l = l.split("#")[0].split()
                if len(l) == 2:
                    res.append((l[0], l[1]))
    return res


def i386_custom_globals(srcdir, arch):
    """The globals of the ARCH part (i386 or x86_64) of xnu's libsyscall/custom/custom.s that are named _i386_*
    (_i386_get_ldt, _i386_set_ldt).  <i386/user_ldt.h> declares them, but the scan skips the headers of the
    directory i386 (the machine-dependent ones of other systems), and syscall_syms.py drops the names (they are
    no system call stubs)."""
    names = set()
    ours = False
    with open(os.path.join(srcdir, "xnu/libsyscall/custom/custom.s"), errors="replace") as f:
        for line in f:
            m = re.match(r"\s*#\s*(if|elif)\s+defined\((\w+)\)", line)
            if m:
                ours = m.group(2) == "__%s__" % arch
                continue
            m = re.match(r"\s*\.globl\s+(_i386_\w+)", line)
            if ours and m:
                names.add(m.group(1))
    return names


# The last macOS release whose SDK has the NEVER_HERE names of libunwind (chosen)
NEVER_HERE_UP_TO = (12, 3)


def never_exported(srcdir, arch="arm64", release=None):
    """The names of NEVER_HERE in Unwind_AppleExtras.cpp of libunwind (the __register_frame_info functions of GCC,
    which unwind.h declares) that the SDK of ARCH and RELEASE does not get.  Despite the name of the macro, its
    $ld$hide symbols hide them only for the targets 10.4 to 10.6 (and it is empty for 32-bit ARM and arm64).  So
    the SDKs of macOS up to NEVER_HERE_UP_TO have them for i386 and x86_64; all others do not."""
    if clang_scan.SCAN_OS == "macos" and arch in ("i386", "x86_64") and release is not None \
            and clang_scan.release_key(release) <= NEVER_HERE_UP_TO:
        return set()
    names = set()
    for root, _, files in os.walk(os.path.join(srcdir, "libunwind")):
        if "Unwind_AppleExtras.cpp" in files:
            with open(os.path.join(root, "Unwind_AppleExtras.cpp"), errors="replace") as f:
                names.update("_" + n for n in re.findall(r"^\s*NEVER_HERE\((\w+)\)", f.read(), re.M))
    return names


def libm_of_macos_only(srcdir, sdk):
    """The functions of Libm's Intel export list that the ARM math.h of the SDK does not declare (__fpclassifyd, __inf,
    drem, gamma, ...).  The list is the one of macOS.  No source has the list of the simulators, so a simulator
    gets the same math functions for x86_64 as for arm64 (a choice)."""
    known = set()
    for h in ("architecture/arm/math.h", "architecture/arm/fenv.h", "complex.h"):
        path = os.path.join(sdk, "usr/include", h)
        if os.path.exists(path):
            with open(path, errors="replace") as f:
                known.update("_" + n for n in TOKEN.findall(re.sub(r"/\*.*?\*/|^\s*#.*?$", "", f.read(), flags=re.S | re.M)))
    return {s for s in libm_intel(srcdir) if s not in known}


def libm_intel(srcdir):
    """Libm's own export list for Intel (libsystem_m)"""
    with open(os.path.join(srcdir, "Libm/Exports/libm_Intel.a.exp")) as f:
        names = [l.split("#")[0].strip() for l in f]
    return {n for n in names if n and "*" not in n}


def kept_symbols(arch, syms, inl, corpus, defs0, srcdir, syscalls, excluded, map_platform="MacOSX", sdk="", release=None):
    kept = {s for s in syms if has_evidence(s, corpus) or HELPER.fullmatch(s[1:])}
    # functions that are inline in the headers but also have an out-of-line
    # definition in the libraries (ctype, htonl, ...)
    kept |= {"_" + n for n in inl if n in defs0}
    kept |= {"_" + n for n in inl if HELPER.fullmatch(n)}
    for a, b in alias_pairs(srcdir):
        kept.add(b)
    sysmap = [os.path.join(srcdir, "xnu/libsyscall/Platforms/syscall.map")]
    # (xnu's create-syscalls.pl reads the directory of "arm64" for arm64_32 and arm64e, "arm" for armv*)
    machine = "arm64" if arch.startswith("arm64") else "arm" if arch.startswith("armv") else arch
    sysmap.append(os.path.join(srcdir, "xnu/libsyscall/Platforms/%s/%s/syscall.map" % (map_platform, machine)))
    for m in sysmap:
        with open(m) as f:
            for l in f:
                p = l.split("#")[0].split()
                if len(p) == 2:
                    # (the target, such as ___stat64, only if create-syscalls.pl makes a stub of that name for
                    # the architecture: for _stat it is _stat64; SYSCALLS are those of ARCH)
                    kept.add(p[0])
                    if p[1] in syscalls:
                        kept.add(p[1])
                    else:
                        kept.discard(p[1])
    # raw system call stubs of libsystem_kernel (___open, ___ulock_wait, ...):
    # the stubs that xnu's create-syscalls.pl makes (helpers/syscall_syms.py)
    kept |= syscalls
    if arch in ("i386", "x86_64"):
        kept |= i386_custom_globals(srcdir, arch)
    if arch in ("x86_64", "i386"):
        if clang_scan.SCAN_OS == "macos":
            kept |= libm_intel(srcdir)
        else:
            macos_only = libm_of_macos_only(srcdir, sdk)
            kept |= libm_intel(srcdir) - macos_only
            kept -= macos_only
    kept -= excluded | never_exported(srcdir, arch, release)
    return kept


def main(argv):
    p = argparse.ArgumentParser(prog="libsystem_syms.py", description="The symbols of libSystem.")
    p.add_argument("sdk")
    p.add_argument("clang")
    p.add_argument("out")
    p.add_argument("srcdir")
    p.add_argument("--archs", required=True, help="the architectures (split at spaces)")
    p.add_argument("--os", default="macos", choices=clang_scan.OS_CHOICES,
                   help="the platform of the scan (the release is then the version of that platform)")
    p.add_argument("--macos", required=True, help="the macOS release of the SDK")
    p.add_argument("--exclude", required=True, help="data/symbols/libsystem-exclude.txt")
    p.add_argument("--errors", help="the file for the errors of clang")
    p.add_argument("--syscalls", help="the system call stubs (syscall_syms.py)")
    p.add_argument("--map-platform", default="MacOSX", help="the directory of xnu's libsyscall/Platforms with the "
                   "syscall.map files (syscall_syms.py --map-platform)")
    p.add_argument("--newer-out", help="write the names that the headers introduce after --macos to this file "
                   "(cut_syms.py takes them out of the lists)")
    a = p.parse_args(argv[1:])
    clang_scan.configure(a.os)
    errfile = open(a.errors, "w") if a.errors else sys.stderr
    try:
        errfile.write("# The headers are read in several modes, strict POSIX and XOPEN among them, and clang\n"
                      "# reports errors for headers that are not meant for such a mode. That is expected\n"
                      "# and does not affect the SDK.\n")
        hdrs = header_list(a.sdk)
        corpus, defs0 = corpus_of(a.srcdir, set(hdrs))
        syscalls = {}
        for w in lines(a.syscalls) if a.syscalls else []:
            syscalls.setdefault(w[0], set()).add(w[1])
        excluded = set(read_symbols(a.exclude))
        newer = set() if a.newer_out else None
        scans = symbols(a.sdk, a.clang, hdrs, a.archs.split(), a.macos, errfile, newer)
        with open(a.out, "w") as f:
            for arch in a.archs.split():
                syms, inl = scans[arch]
                for s in sorted(kept_symbols(arch, syms, inl, corpus, defs0, a.srcdir, syscalls.get(arch, set()), excluded, a.map_platform, a.sdk, a.macos)):
                    f.write("%s %s\n" % (arch, s))
        if newer is not None:
            with open(a.newer_out, "w") as f:
                f.write("".join(n + "\n" for n in sorted(newer)))
    finally:
        if a.errors:
            errfile.close()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
