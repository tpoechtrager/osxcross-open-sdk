#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""syscall_syms.py XNU_DIR WORK_DIR OUT --archs "ARCH..."

The system call stubs that libsystem_kernel exports (___open, ___accept, ...).
They are made by xnu's own script, libsyscall/xcodescripts/create-syscalls.pl,
which the build of libsyscall runs on bsd/kern/syscalls.master: it decides
which calls get a stub (the NO_SYSCALL_STUB mark, the #if lines of the master
file, the stubs for the double-underscore names that Libc wraps).  The
script writes one assembler file per stub; the name of the file is the
symbol.  The files that custom.s defines on x86_64 are added (the only
architecture-specific global of custom.s that is not a stub file).

A stub file does not always define the symbol of its name.  If a line of a syscall.map takes over the plain name of an
architecture (i386: _close is ___close_nocancel), the script writes the stub of that architecture as "__" and the
name (___close) in the #else branch of the file.

Writes "ARCH symbol" lines (Mach-O names) for the architectures of --archs.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys


def arch_macro(arch):
    """The machine macro that create-syscalls.pl writes for ARCH: __arm__ for armv*, __arm64__ for arm64*."""
    return "arm64" if arch.startswith("arm64") else "arm" if arch.startswith("armv") else arch


def renamed_stubs(text, archs):
    """{arch: names} of the #else branches of the stub file TEXT: the stubs that the architectures of ARCHS that the
    #if before does not name get under another name."""
    res = {a: set() for a in archs}
    for m in re.finditer(r"^#if (defined\(__\w+__\)(?: \|\| defined\(__\w+__\))*)\s*\n__SYSCALL2\([^\n]*\n"
                         r"#else\s*\n__SYSCALL2\(([^,\s]+),", text, re.M):
        named = set(re.findall(r"defined\(__(\w+?)__\)", m.group(1)))
        for a in archs:
            if arch_macro(a) not in named:
                res[a].add(m.group(2))
    return res


def main(argv):
    p = argparse.ArgumentParser(prog="syscall_syms.py", description="The system call stubs of libsystem_kernel.")
    p.add_argument("xnu")
    p.add_argument("work")
    p.add_argument("out")
    p.add_argument("--archs", required=True, help="the architectures of the release (split at spaces), for the ARCHS of the script")
    p.add_argument("--map-platform", default="MacOSX", help="the directory of xnu's libsyscall/Platforms with the "
                   "syscall.map files of the platform (the MAP_PLATFORM of Libsyscall.xcodeproj: MacOSX, iPhoneOS)")
    a = p.parse_args(argv[1:])
    xnu, work, out = a.xnu, a.work, a.out
    ls = os.path.join(xnu, "libsyscall")
    outdir = os.path.join(work, "syscall-stubs")
    shutil.rmtree(outdir, ignore_errors=True)
    os.makedirs(outdir)
    env = dict(os.environ, ARCHS=" ".join(a.archs.split()))
    r = subprocess.run(
        ["perl", os.path.join(ls, "xcodescripts", "create-syscalls.pl"),
         os.path.join(xnu, "bsd", "kern", "syscalls.master"),
         os.path.join(ls, "custom"), os.path.join(ls, "Platforms"), a.map_platform, outdir],
        env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
    if r.returncode != 0:
        sys.stderr.write("syscall_syms.py: create-syscalls.pl failed:\n%s%s" % (r.stdout[-2000:], r.stderr[-2000:]))
        return 1
    archs = a.archs.split()
    names = set()
    renamed = {arch: set() for arch in archs}
    for fn in os.listdir(outdir):
        if fn.endswith(".s") and fn != "custom.s":
            names.add(fn[:-2])
            with open(os.path.join(outdir, fn), errors="replace") as f:
                for arch, more in renamed_stubs(f.read(), archs).items():
                    renamed[arch] |= more
    # globals of custom.s (the i386 ones are not for macOS on x86_64 or arm64)
    with open(os.path.join(ls, "custom", "custom.s"), errors="replace") as f:
        for line in f:
            m = re.match(r"\s*\.globl\s+(\S+)", line)
            if m and not m.group(1).startswith("_i386_"):
                names.add(m.group(1))
    if len(names) < 300:
        sys.stderr.write("syscall_syms.py: only %d stubs, something went wrong\n" % len(names))
        return 1
    with open(out, "w") as f:
        for arch in archs:
            for n in sorted(names | renamed[arch]):
                f.write("%s %s\n" % (arch, n))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
