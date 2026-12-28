#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Take out of a symbol list what came after a version of the platform (make-open-sdk.sh --ios-version).

usage: cut_syms.py SYMS --version V --newer FILE --introduced FILE
SYMS has "ARCH SYMBOL" lines and is changed in place.  --newer: the names that the headers introduce after V
(libsystem_syms.py --newer-out), one per line.  --introduced: "SYMBOL VERSION" lines for names that no header
annotates (data/symbols/ios-introduced.txt).  A name that no source says anything about stays.
"""
import argparse
import sys


def vkey(v):
    return tuple(int(x) for x in (v.split(".") + ["0"])[:2])


def dropped(name, newer):
    """NAME is in NEWER, is a variant of it (NAME$NOCANCEL), or the stub of a system call of it (___NAME)"""
    base = name.split("$")[0]
    if name in newer or base in newer:
        return True
    if not base.startswith("___"):
        return False
    call = base[2:]
    return call in newer or (call.endswith("_nocancel") and call[:-len("_nocancel")] in newer)


def main(argv):
    p = argparse.ArgumentParser(prog="cut_syms.py", description="Cut a symbol list at a platform version.")
    p.add_argument("syms")
    p.add_argument("--version", required=True)
    p.add_argument("--newer", required=True)
    p.add_argument("--introduced", required=True)
    a = p.parse_args(argv[1:])
    with open(a.newer) as f:
        newer = set(f.read().split())
    with open(a.introduced) as f:
        for line in f:
            w = line.split("#")[0].split()
            if len(w) == 2 and vkey(w[1]) > vkey(a.version):
                newer.add(w[0])
    with open(a.syms) as f:
        lines = f.read().splitlines()
    kept = [l for l in lines if not dropped(l.split()[1], newer)]
    with open(a.syms, "w") as f:
        f.write("".join(l + "\n" for l in kept))
    print("cut at %s: %d of %d names left out" % (a.version, len(lines) - len(kept), len(lines)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
