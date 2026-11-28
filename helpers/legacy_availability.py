#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""legacy_availability.py INCLUDE HEADER...

The availability macros of the form __OSX_AVAILABLE_BUT_DEPRECATED(__MAC_10_5, __MAC_10_13, ...)
(Availability.h) expand to __AVAILABILITY_INTERNAL__MAC_10_5_DEP__MAC_10_13 (and _MSG), which
AvailabilityInternalLegacy.h defines.  The Open SDK makes that header from the template of
AvailabilityVersions-138.7, which has these macros only for some pairs of releases (for 10.5 up to a
deprecation in 10.12, not 10.13); the headers of an older project can name another pair (CMSDecoder.h
of the Security of macOS 10.14: 10.5, deprecated in 10.13).  Every such use in a HEADER whose macro the Availability*.h of INCLUDE do not
define gets a definition in that header, before its first #include, in the form of the template
(availability(macosx,introduced=...,deprecated=...[,message=...])).  Prints the changed headers.
"""
import argparse
import glob
import os
import re
import sys

USE = re.compile(r"__OSX_AVAILABLE_BUT_DEPRECATED(_MSG)?\s*\(\s*__MAC_(\d+(?:_\d+)*)\s*,\s*__MAC_(\d+(?:_\d+)*)\s*,")
DEFINED = re.compile(r"#\s*define\s+(__AVAILABILITY_INTERNAL__MAC_\w+)")


def defined_macros(include):
    res = set()
    for p in glob.glob(os.path.join(include, "Availability*.h")):
        with open(p, errors="replace") as f:
            res.update(DEFINED.findall(f.read()))
    return res


def definitions(text, have):
    """The #define lines that TEXT needs (sorted), for the macros that are neither in HAVE nor defined in
    TEXT itself (so that a second run changes nothing)."""
    have = have | set(DEFINED.findall(text))
    res = {}
    for msg, intro, dep in USE.findall(text):
        name = "__AVAILABILITY_INTERNAL__MAC_%s_DEP__MAC_%s%s" % (intro, dep, msg)
        if name in have:
            continue
        attr = "availability(macosx,introduced=%s,deprecated=%s%s)" % (
            intro.replace("_", "."), dep.replace("_", "."), ",message=_msg" if msg else "")
        res[name] = "#define %s%s __attribute__((%s))\n" % (name, "(_msg)" if msg else "", attr)
    return [res[n] for n in sorted(res)]


def fix(path, have):
    """Add the definitions that the header PATH needs; True if it was changed."""
    with open(path, errors="surrogateescape") as f:
        text = f.read()
    defs = definitions(text, have)
    if not defs:
        return False
    block = "".join("#ifndef %s\n%s#endif\n" % (d.split()[1].split("(")[0], d) for d in defs)
    m = re.search(r"^#\s*include", text, re.M)
    if not m:
        sys.exit("legacy_availability.py: %s has no #include to put the definitions before" % path)
    text = text[:m.start()] + block + text[m.start():]
    with open(path, "w", errors="surrogateescape") as f:
        f.write(text)
    return True


def main(argv):
    p = argparse.ArgumentParser(prog="legacy_availability.py", description="Define the legacy deprecation macros "
                                "that a header uses and the Availability headers lack.")
    p.add_argument("include", help="usr/include of the stage")
    p.add_argument("headers", nargs="+")
    a = p.parse_args(argv[1:])
    have = defined_macros(a.include)
    for h in a.headers:
        if fix(h, have):
            print(h)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
