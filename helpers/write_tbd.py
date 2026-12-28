#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Write a TAPI text stub (tbd v4).

usage: write_tbd.py OUT INSTALL_NAME CURRENT_VERSION SYMFILE [--compat V] [--reexport-symbols SYMFILE]
       [--weak-symbols SYMFILE] [--reexport-library INSTALL_NAME]... --archs "ARCH..."
SYMFILE lines: "<arch> <symbol>" with arch i386, x86_64, arm64, arm64_32 or 32-bit ARM (arm64e/x86_64h
share the symbols of arm64/x86_64); --archs: the architectures of the stub, lines of
other architectures are ignored.
"""
import argparse
import os
import re
import sys


def q(s):
    return s if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.]*", s) else "'" + s.replace("'", "''") + "'"

def wrap(items, indent, width=96, first_prefix=""):
    lines, cur = [], ""
    for i, it in enumerate(items):
        piece = it + ("," if i != len(items) - 1 else "")
        if cur and len(cur) + 1 + len(piece) > width:
            lines.append(cur); cur = piece
        else:
            cur = (cur + " " + piece) if cur else piece
    lines.append(cur)
    return ("\n" + " " * indent).join(lines)

def read_arch_symbols(path, archs):
    """{arch: set of symbols} of a file of "<arch> <symbol>" lines, for the architectures ARCHS"""
    syms = {a: set() for a in archs}
    with open(path) as f:
        for l in f:
            p = l.split()
            if len(p) == 2 and p[0] in syms:
                syms[p[0]].add(p[1])
    return syms


def main(argv):
    ap = argparse.ArgumentParser(prog="write_tbd.py", description="Write a TAPI text stub (tbd v4).")
    ap.add_argument("out")
    ap.add_argument("install")
    ap.add_argument("current")
    ap.add_argument("symfile")
    ap.add_argument("--compat", help="the compatibility version")
    ap.add_argument("--reexport-symbols", dest="resyms", metavar="SYMFILE",
                    help="symbols re-exported from another library")
    ap.add_argument("--weak-symbols", dest="weaksyms", metavar="SYMFILE",
                    help="the exported and re-exported symbols that are weak definitions")
    ap.add_argument("--reexport-library", dest="relibs", action="append", default=[], metavar="INSTALL_NAME",
                    help="re-export a whole library (tbd reexported-libraries), may be repeated")
    ap.add_argument("--os", default="macos", choices=("macos", "ios", "ios-simulator", "tvos", "tvos-simulator", "watchos", "watchos-simulator", "xros", "xros-simulator"),
                    help="the platform of the targets: macos (default), ios (arm64, arm64e), watchos (arm64_32), xros (arm64) or "
                    "one of them with -simulator")
    ap.add_argument("--archs", required=True, help="the architectures of the stub (split at spaces)")
    ap.add_argument("--no-arm64e", action="store_true", help="no arm64e target for arm64")
    args = ap.parse_args(argv[1:])
    archs = tuple(args.archs.split())
    out, install, cur, compat, resyms = args.out, args.install, args.current, args.compat, args.resyms
    syms = read_arch_symbols(args.symfile, archs)
    objc = {a: set() for a in archs}
    eh = {a: set() for a in archs}
    for a_ in archs:
        for n in list(syms[a_]):
            if n.startswith("_OBJC_CLASS_$_"):
                objc[a_].add(n[len("_OBJC_CLASS_$_"):]); syms[a_].discard(n)
            elif n.startswith("_OBJC_EHTYPE_$_"):
                eh[a_].add(n[len("_OBJC_EHTYPE_$_"):]); syms[a_].discard(n)
            elif n.startswith("_OBJC_METACLASS_$_"):
                syms[a_].discard(n)
    tmap = {"i386": ["i386-macos"], "x86_64": ["x86_64-macos"], "arm64": ["arm64-macos", "arm64e-macos"]}
    if args.os == "ios":
        tmap = {"arm64": ["arm64-ios", "arm64e-ios"], "armv6": ["armv6-ios"], "armv7": ["armv7-ios"], "armv7s": ["armv7s-ios"]}
    elif args.os == "ios-simulator":
        tmap = {"x86_64": ["x86_64-ios-simulator"], "arm64": ["arm64-ios-simulator"]}
    elif args.os != "macos":
        # tvos, watchos (arm64_32, arm64 and armv7k for the device), xros; each architecture with the platform's TextAPI name
        # (LLVM's llvm/include/llvm/TextAPI/Platform.h: ios, tvos, watchos, xros; simulator: <name>-simulator)
        tmap = {a_: ["%s-%s" % (a_, args.os)] for a_ in ("arm64_32", "arm64", "x86_64", "armv7k")}
    if args.no_arm64e:
        tmap = {a_: [t for t in ts if not t.startswith("arm64e-")] for a_, ts in tmap.items()}
    for a_ in archs:
        if a_ not in tmap:
            sys.exit("write_tbd.py: no %s target for %s" % (args.os, a_))
    # group: symbols common to all arches (a release with one architecture has only this group), then per arch
    allt = [t for a in archs for t in tmap[a]]

    def common(d):
        r = set(d[archs[0]])
        for a in archs[1:]:
            r &= d[a]
        return r
    weak = read_arch_symbols(args.weaksyms, archs) if args.weaksyms else {a: set() for a in archs}
    rs = read_arch_symbols(resyms, archs) if resyms else {a: set() for a in archs}
    for a in archs:
        unknown = weak[a] - syms[a] - rs[a]
        if unknown:
            sys.exit("write_tbd.py: weak symbols that the library does not export (%s): %s" % (a, " ".join(sorted(unknown))))
    weak_ex = {a: syms[a] & weak[a] for a in archs}
    weak_re = {a: rs[a] & weak[a] for a in archs}
    for a in archs:
        syms[a] -= weak[a]
        rs[a] -= weak[a]
    both = common(syms)
    o = ["--- !tapi-tbd", "tbd-version:     4",
         "targets:         [ %s ]" % ", ".join(allt),
         "install-name:    '%s'" % install, "current-version: %s" % cur]
    if compat: o.append("compatibility-version: %s" % compat)
    if args.relibs:
        o.append("reexported-libraries:")
        o.append("  - targets:         [ %s ]" % ", ".join(allt))
        o.append("    libraries:       [ %s ]" % ", ".join(q(n) for n in args.relibs))
    o.append("exports:")
    def block(targets, names, key="symbols"):
        if not names: return
        o.append("  - targets:         [ %s ]" % ", ".join(targets))
        o.append("    %s:%s[ %s ]" % (key, " " * (17 - len(key)), wrap([q(n) for n in sorted(names)], 21)))
    block(allt, both)
    if len(archs) > 1:
        for a in archs:
            block(tmap[a], syms[a] - both)
    for key, d in (("objc-classes", objc), ("objc-eh-types", eh), ("weak-symbols", weak_ex)):
        c = common(d)
        block(allt, c, key)
        if len(archs) > 1:
            for a in archs:
                block(tmap[a], d[a] - c, key)
    if resyms:
        # symbols re-exported from another library (as tapi writes them)
        o.append("reexports:")
        for key, d in (("symbols", rs), ("weak-symbols", weak_re)):
            rb = common(d)
            groups = [(allt, rb)]
            if len(archs) > 1:
                groups += [(tmap[a], d[a] - rb) for a in archs]
            for tg, names in groups:
                if names:
                    o.append("  - targets:         [ %s ]" % ", ".join(tg))
                    o.append("    %s:%s[ %s ]" % (key, " " * (17 - len(key)), wrap([q(n) for n in sorted(names)], 22)))
    o.append("...")
    if os.path.lexists(out):
        os.unlink(out)   # never write through a symlink
    with open(out, "w") as f:
        f.write("\n".join(o) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
