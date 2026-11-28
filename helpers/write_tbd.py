#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Write a TAPI text stub (tbd v4).

usage: write_tbd.py OUT INSTALL_NAME CURRENT_VERSION SYMFILE [--compat V] [--reexport-symbols SYMFILE]
       [--reexport-library INSTALL_NAME]...
SYMFILE lines: "<arch> <symbol>" with arch x86_64 or arm64 (arm64e/x86_64h
share the symbols of arm64/x86_64).
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python3 -I leaves it out
from clang_scan import ARCHS  # noqa: E402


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

def read_arch_symbols(path):
    """{arch: set of symbols} of a file of "<arch> <symbol>" lines"""
    syms = {a: set() for a in ARCHS}
    with open(path) as f:
        for l in f:
            p = l.split()
            if len(p) == 2:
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
    ap.add_argument("--reexport-library", dest="relibs", action="append", default=[], metavar="INSTALL_NAME",
                    help="re-export a whole library (tbd reexported-libraries), may be repeated")
    args = ap.parse_args(argv[1:])
    out, install, cur, compat, resyms = args.out, args.install, args.current, args.compat, args.resyms
    syms = read_arch_symbols(args.symfile)
    objc = {a: set() for a in ARCHS}
    eh = {a: set() for a in ARCHS}
    for a_ in ARCHS:
        for n in list(syms[a_]):
            if n.startswith("_OBJC_CLASS_$_"):
                objc[a_].add(n[len("_OBJC_CLASS_$_"):]); syms[a_].discard(n)
            elif n.startswith("_OBJC_EHTYPE_$_"):
                eh[a_].add(n[len("_OBJC_EHTYPE_$_"):]); syms[a_].discard(n)
            elif n.startswith("_OBJC_METACLASS_$_"):
                syms[a_].discard(n)
    tmap = {"i386": ["i386-macos"], "x86_64": ["x86_64-macos"], "arm64": ["arm64-macos", "arm64e-macos"]}
    # group: symbols common to all arches (a release with one architecture has only this group), then per arch
    allt = [t for a in ARCHS for t in tmap[a]]

    def common(d):
        r = set(d[ARCHS[0]])
        for a in ARCHS[1:]:
            r &= d[a]
        return r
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
    if len(ARCHS) > 1:
        for a in ARCHS:
            block(tmap[a], syms[a] - both)
    for key, d in (("objc-classes", objc), ("objc-eh-types", eh)):
        c = common(d)
        block(allt, c, key)
        if len(ARCHS) > 1:
            for a in ARCHS:
                block(tmap[a], d[a] - c, key)
    if resyms:
        # symbols re-exported from another library (as tapi writes them)
        rs = read_arch_symbols(resyms)
        rb = common(rs)
        o.append("reexports:")
        groups = [(allt, rb)]
        if len(ARCHS) > 1:
            groups += [(tmap[a], rs[a] - rb) for a in ARCHS]
        for tg, names in groups:
            if names:
                o.append("  - targets:         [ %s ]" % ", ".join(tg))
                o.append("    symbols:          [ %s ]" % wrap([q(n) for n in sorted(names)], 22))
    o.append("...")
    if os.path.lexists(out):
        os.unlink(out)   # never write through a symlink
    with open(out, "w") as f:
        f.write("\n".join(o) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
