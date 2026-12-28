#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build the startup objects of Apple's Csu project (crt1.10.6.o, ...) for usr/lib of the SDK.

usage: write_csu_objects.py --min-target VERSION --needed
       write_csu_objects.py --remove OUTDIR --min-target VERSION
       write_csu_objects.py CSU OUTDIR --min-target VERSION --archs "i386 x86_64"
                            --clang CLANG --sysroot DIR

A program for a deployment target below macOS 10.8 is linked with one of these objects
(a program for 10.8 and later has none: the linker finds main by itself).  Which object
a deployment target needs is decided by the drivers, not by the SDK
(clang, clang/lib/Driver/ToolChains/Darwin.cpp, addStartObjectFileArgs):

    executable   target below 10.5: crt1.o, 10.5: crt1.10.5.o, 10.6 and 10.7: crt1.10.6.o
    -dynamiclib  target below 10.5: dylib1.o, 10.5: dylib1.10.5.o
    -bundle      target below 10.6: bundle1.o
    -pg          target below 10.9: gcrt1.o

An SDK gets the objects that a deployment target from --min-target up to its own release
needs.  ld64 (Options.cpp) only warns "Csu support file ... not found, changing to target
macOS 10.8" when one is missing.  The objects are made as the Makefile of Csu does it
(its rules crt1.v1.o ... lazydylib1.o and the targets install_macosx; the flags are those
of the rules): one object per source file, for the architectures i386 and x86_64 (the Macs with
arm64 start at macOS 11.0), put together to one object, and a fat file for more than one
architecture.  Csu links the objects with "clang -r", which needs ld64: here the assembler text of
the sources is joined and assembled instead, so that clang is the only tool.
--remove deletes the objects of OUTDIR that --min-target does not need (a rerun of the step with a higher
minimum must not leave the old ones).
--needed only answers whether --min-target needs any object (exit status 0), and prints nothing.
"""
import argparse
import os
import struct
import subprocess
import sys
import tempfile

# object in usr/lib, the first deployment target that does NOT need it (Darwin.cpp, see above)
NEEDS = [
    ("crt1.o", (10, 5)),
    ("dylib1.o", (10, 5)),
    ("crt1.10.5.o", (10, 6)),
    ("dylib1.10.5.o", (10, 6)),
    ("bundle1.o", (10, 6)),
    ("crt1.10.6.o", (10, 8)),
    ("gcrt1.o", (10, 9)),
]

# name in usr/lib: (rule of the Makefile, sources, -mmacosx-version-min, other flags, defines)
# (the rules of Csu-79, Csu-85 and Csu-88 are the same, the Makefile of Csu-88 has no
# rule for gcrt1.o)
RECIPES = {
    "crt1.10.6.o": ("crt1.v3.o", ["start.s", "crt.c"], "10.6", [], ["ADD_PROGRAM_VARS"]),
    "crt1.10.5.o": ("crt1.v2.o", ["start.s", "crt.c", "dyld_glue.s"], "10.5", [], ["CRT"]),
    "crt1.o": ("crt1.v1.o", ["start.s", "crt.c", "dyld_glue.s"], "10.4", ["-mdynamic-no-pic"],
               ["CRT", "OLD_LIBSYSTEM_SUPPORT"]),
    "gcrt1.o": ("gcrt1.o", ["start.s", "crt.c", "dyld_glue.s"], "10.4", [], ["GCRT", "OLD_LIBSYSTEM_SUPPORT"]),
    "dylib1.10.5.o": ("dylib1.v2.o", ["dyld_glue.s"], "10.5", [], ["CFM_GLUE"]),
    "dylib1.o": ("dylib1.v1.o", ["dyld_glue.s", "icplusplus.c"], "10.4", [], ["CFM_GLUE"]),
    "bundle1.o": ("bundle1.v1.o", ["dyld_glue.s"], "10.4", [], []),
}

# --ios (make-open-sdk.sh --ios-version): Clang links crt1.3.1.o for iOS targets below 6.0 (Darwin.cpp); the rule
# crt1.v4.o of Csu-85, which its target install_iphone installs under that name
NEEDS_IOS = [("crt1.3.1.o", (6, 0))]
RECIPES["crt1.3.1.o"] = ("crt1.v4.o", ["start.s", "crt.c"], "3.1", [], ["ADD_PROGRAM_VARS"])

# the architectures the objects are made for (the SDK's others need none)
ARCHS = ("i386", "x86_64")
ARCHS_IOS = ("armv6", "armv7", "armv7s")
# Mach-O: magic (little endian), and the offsets of cputype and cpusubtype in the header
MH_MAGIC, MH_MAGIC_64 = 0xFEEDFACE, 0xFEEDFACF
FAT_MAGIC = 0xCAFEBABE
FAT_ALIGN = 12  # 2**12, the alignment of lipo for i386 and x86_64


def die(msg):
    sys.stderr.write("write_csu_objects.py: %s\n" % msg)
    sys.exit(1)


def version(s):
    try:
        major, minor = s.split(".")[:2]
        return int(major), int(minor)
    except ValueError:
        die("not a version like 10.6: %s" % s)


def needed(min_target, ios=False):
    """The objects that a deployment target from min_target needs, in the order of NEEDS"""
    m = version(min_target)
    return [name for name, lt in (NEEDS_IOS if ios else NEEDS) if m < lt]


def remove_unneeded(outdir, min_target, ios=False):
    """Delete the startup objects in OUTDIR that min_target does not need; the names that were deleted"""
    keep = set(needed(min_target, ios))
    gone = []
    for name, _ in NEEDS + NEEDS_IOS:
        p = os.path.join(outdir, name)
        if name not in keep and os.path.lexists(p):
            os.remove(p)
            gone.append(name)
    return gone


def run(cmd):
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
    if r.returncode != 0:
        die("failed: %s\n%s" % (" ".join(cmd), r.stderr.strip()))
    return r


def build_thin(csu, name, arch, clang, sysroot, tmp, ios=False):
    """One object for one architecture: the sources of the recipe, joined as assembler text"""
    rule, sources, minver, flags, defines = RECIPES[name]
    target = "%s-apple-%s%s" % (arch, "ios" if ios else "macosx", minver)
    common = [clang, "-target", target, "-isysroot", sysroot] + ["-D" + d for d in defines]
    text = []
    for i, src in enumerate(sources):
        path = os.path.join(csu, src)
        if not os.path.isfile(path):
            die("Csu has no %s" % src)
        out = os.path.join(tmp, "%s.%s.%d.s" % (name, arch, i))
        if src.endswith(".c"):
            run(common + ["-Os"] + flags + ["-S", "-o", out, path])
        else:
            # preprocessed like clang does a .s file of a Darwin target (the sources have #if)
            run(common + ["-E", "-P", "-x", "assembler-with-cpp", "-o", out, path])
        with open(out) as f:
            # (every part starts in __text, as it does in its own object)
            text.append("\t.text\n" + f.read() + "\n")
    joined = os.path.join(tmp, "%s.%s.s" % (name, arch))
    with open(joined, "w") as f:
        f.write("".join(text))
    obj = os.path.join(tmp, "%s.%s.o" % (name, arch))
    run([clang, "-target", target, "-c", "-x", "assembler", "-o", obj, joined])
    return obj


def fat(thin, out, shift=FAT_ALIGN):
    """The architectures' objects as one fat file (one object: the object itself)"""
    blobs = []
    for path in thin:
        with open(path, "rb") as f:
            data = f.read()
        magic, cputype, cpusubtype = struct.unpack("<III", data[:12])
        if magic not in (MH_MAGIC, MH_MAGIC_64):
            die("%s is no Mach-O object" % path)
        blobs.append((cputype, cpusubtype, data))
    if len(blobs) == 1:
        with open(out, "wb") as f:
            f.write(blobs[0][2])
        return
    align = 1 << shift
    cur = align
    table = b""
    body = b""
    for cputype, cpusubtype, data in sorted(blobs):
        table += struct.pack(">IIIII", cputype, cpusubtype, cur, len(data), shift)
        body += data + b"\0" * (-len(data) % align)
        cur += len(data) + -len(data) % align
    head = struct.pack(">II", FAT_MAGIC, len(blobs)) + table
    with open(out, "wb") as f:
        f.write(head + b"\0" * (align - len(head)) + body)


def main(argv):
    ap = argparse.ArgumentParser(prog="write_csu_objects.py", description="Build the startup objects of Csu.")
    ap.add_argument("csu", nargs="?", help="the clone of Csu")
    ap.add_argument("outdir", nargs="?", help="usr/lib of the SDK")
    ap.add_argument("--min-target", required=True)
    ap.add_argument("--remove", metavar="OUTDIR", help="delete the objects that --min-target does not need")
    ap.add_argument("--needed", action="store_true", help="exit status 0 if --min-target needs any object")
    ap.add_argument("--archs", default="", help="the architectures of the SDK, separated by spaces")
    ap.add_argument("--clang")
    ap.add_argument("--ios", action="store_true", help="the objects of iOS (armv6, armv7, armv7s) instead of macOS")
    ap.add_argument("--sysroot", help="the stage of the SDK (has usr/include/Availability.h)")
    a = ap.parse_args(argv[1:])
    objs = needed(a.min_target, a.ios)
    if a.remove:
        for name in remove_unneeded(a.remove, a.min_target, a.ios):
            print("removed %s" % name)
        return 0
    if a.needed:
        return 0 if objs else 1
    if not (a.csu and a.outdir and a.clang and a.sysroot):
        ap.error("CSU, OUTDIR, --clang and --sysroot are needed")
    archs = [x for x in a.archs.split() if x in (ARCHS_IOS if a.ios else ARCHS)]
    if not archs:
        return 0
    makefile = open(os.path.join(a.csu, "Makefile")).read()
    os.makedirs(a.outdir, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for name in objs:
            rule = RECIPES[name][0]
            if "$(SYMROOT)/%s:" % rule not in makefile:
                print("%s: not in this Csu (no rule %s in its Makefile)" % (name, rule))
                continue
            thin = [build_thin(a.csu, name, arch, a.clang, a.sysroot, tmp, a.ios) for arch in archs]
            # (ARM slices are aligned to 2**14: calculateAlignment in LLVM's llvm/lib/Object/MachOUniversalWriter.cpp)
            fat(thin, os.path.join(a.outdir, name), 14 if a.ios else FAT_ALIGN)
            print("%s (%s)" % (name, ", ".join(archs)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
