#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""spi_syms.py SRCDIR LIST OUT --archs "ARCH..." --macos RELEASE

The private symbols of libSystem of LIST (data/symbols/libsystem-spi.txt:
"<symbol> <project> <header> <first>" lines) for the macOS release RELEASE: those
whose first release is RELEASE or earlier.  Each of them must be declared by the
header (a path inside the project) and named by a source file of the project that
is not a test; the header of a release before the first must not declare it.
Otherwise the list does not fit the sources: an error.

Writes "ARCH symbol" lines for every architecture of --archs (split at spaces; the
symbols are the same for every architecture).
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python3 -I leaves it out
from data_files import lines  # noqa: E402

SOURCES = (".c", ".cpp", ".m", ".mm", ".s", ".S")
SKIP_DIRS = {".git", "test", "tests", "testing", "unit-tests"}


def names_in(path):
    with open(path, errors="replace") as f:
        return set(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", f.read()))


def source_names(project):
    """every name in the source files of PROJECT (without the tests)"""
    res = set()
    for root, dirs, files in os.walk(project):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for fn in sorted(files):
            if fn.endswith(SOURCES):
                res |= names_in(os.path.join(root, fn))
    return res


def spi_symbols(srcdir, entries):
    """(symbols, left out, errors) for ENTRIES [(symbol, project, header)]"""
    syms, missing, errors = [], [], []
    cache = {}
    for sym, proj, hdr in entries:
        name = sym[1:]
        pdir = os.path.join(srcdir, proj)
        hpath = os.path.join(pdir, hdr)
        if not os.path.isfile(hpath):
            missing.append(sym)  # the release does not have the header (libmalloc of macOS 10.13 has no make_tapi_happy.h)
            continue
        if name not in names_in(hpath):
            missing.append(sym)
            continue
        if proj not in cache:
            cache[proj] = source_names(pdir)
        if name not in cache[proj]:
            errors.append("%s: %s/%s declares it, but no source file of %s names it" % (sym, proj, hdr, proj))
            continue
        syms.append(sym)
    return syms, missing, errors


def release_key(r):
    return tuple(int(x) for x in r.split("."))


def check_first(entries, release, syms, missing):
    """the errors of the column <first> of ENTRIES [(symbol, project, header, first)] for RELEASE: a symbol of
    RELEASE or earlier must be in SYMS, a later one in MISSING"""
    errors = []
    for sym, proj, hdr, first in entries:
        if release_key(first) <= release_key(release) and sym in missing:
            errors.append("%s: from macOS %s on, but %s/%s of macOS %s does not declare it" % (sym, first, proj, hdr, release))
        elif release_key(first) > release_key(release) and sym in syms:
            errors.append("%s: from macOS %s on, but %s/%s of macOS %s declares it" % (sym, first, proj, hdr, release))
    return errors


def main(argv):
    p = argparse.ArgumentParser(prog="spi_syms.py", description="The private symbols of libSystem of a release.")
    p.add_argument("srcdir")
    p.add_argument("list")
    p.add_argument("out")
    p.add_argument("--archs", required=True, help="the architectures (split at spaces)")
    p.add_argument("--macos", required=True, help="the macOS release of the SDK")
    a = p.parse_args(argv[1:])
    entries = []
    for w in lines(a.list):
        if len(w) != 4 or not w[0].startswith("_") or not re.fullmatch(r"\d+\.\d+", w[3]):
            sys.exit("spi_syms.py: %s: bad line: %s" % (a.list, " ".join(w)))
        entries.append(tuple(w))
    syms, missing, errors = spi_symbols(a.srcdir, [e[:3] for e in entries])
    errors += check_first(entries, a.macos, syms, missing)
    if errors:
        sys.exit("spi_syms.py: " + "\nspi_syms.py: ".join(errors))
    if missing:
        print("newer than macOS %s: %s" % (a.macos, " ".join(missing)))
    with open(a.out, "w") as f:
        for arch in a.archs.split():
            for s in syms:
                f.write("%s %s\n" % (arch, s))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
