#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""security_headers.py SECURITY DEST

Copies the public headers of Security.framework: the files that Security.h
and a few other entry points reach through #include <Security/...>.  They
are taken from the header_symlinks directory of the Security project
(symlinks are followed); a tag without one (Security-59754 of macOS 11.3)
has the public headers only in its Xcode project: the headers with the
attribute Public in the Headers phase of the target Security_osx of
Security.xcodeproj.
"""
import argparse
import os
import re
import shutil
import sys

ENTRY_POINTS = ["Security.h", "AuthorizationPlugin.h", "CodeSigning.h", "SecAsn1Coder.h", "SecAsn1Templates.h",
                "SecureDownload.h", "eisl.h"]
# the target of the macOS framework in Security.xcodeproj
MACOS_TARGET = "Security_osx"


def parse_pbxproj(text):
    """The object tree of a project.pbxproj (the old-style property list format)."""
    tok = re.compile(r'\s+|//[^\n]*|/\*.*?\*/|"((?:[^"\\]|\\.)*)"|([A-Za-z0-9_$+./:<>-]+)|([{}()=;,])', re.S)
    tokens, pos = [], 0
    while pos < len(text):
        m = tok.match(text, pos)
        if not m:
            raise ValueError("bad character at offset %d" % pos)
        pos = m.end()
        if m.group(1) is not None:
            tokens.append(("s", re.sub(r'\\(.)', r'\1', m.group(1))))
        elif m.group(2) is not None:
            tokens.append(("s", m.group(2)))
        elif m.group(3) is not None:
            tokens.append(("p", m.group(3)))
    i = [0]

    def value():
        kind, v = tokens[i[0]]
        i[0] += 1
        if kind == "s":
            return v
        if v == "{":
            d = {}
            while tokens[i[0]] != ("p", "}"):
                k = value()
                if tokens[i[0]] != ("p", "="):
                    raise ValueError("'=' expected after %s" % k)
                i[0] += 1
                d[k] = value()
                if tokens[i[0]] == ("p", ";"):
                    i[0] += 1
            i[0] += 1
            return d
        if v == "(":
            a = []
            while tokens[i[0]] != ("p", ")"):
                a.append(value())
                if tokens[i[0]] == ("p", ","):
                    i[0] += 1
            i[0] += 1
            return a
        raise ValueError("unexpected %r" % v)
    return value()


def public_headers(project_dir, target):
    """{name: path} of the headers with the attribute Public in the Headers phase of target."""
    with open(os.path.join(project_dir, "project.pbxproj"), errors="replace") as f:
        objs = parse_pbxproj(f.read())["objects"]
    parent = {}
    for oid, o in objs.items():
        for c in o.get("children", []):
            parent[c] = oid

    def path_of(oid):
        parts = []
        while oid in objs:
            o = objs[oid]
            if "path" in o:
                parts.append(o["path"])
            tree = o.get("sourceTree", "<group>")
            if tree == "SOURCE_ROOT":
                break
            if tree != "<group>":
                raise ValueError("%s: sourceTree %s" % (o.get("path"), tree))
            oid = parent.get(oid)
        return os.path.join(os.path.dirname(os.path.abspath(project_dir)), *reversed(parts))

    targets = [o for o in objs.values() if o.get("isa") == "PBXNativeTarget" and o.get("name") == target]
    if len(targets) != 1:
        raise ValueError("%d targets named %s" % (len(targets), target))
    res = {}
    for ph in targets[0]["buildPhases"]:
        if objs[ph].get("isa") != "PBXHeadersBuildPhase":
            continue
        for bf in objs[ph]["files"]:
            b = objs[bf]
            if "Public" in b.get("settings", {}).get("ATTRIBUTES", []):
                p = path_of(b["fileRef"])
                res[os.path.basename(p)] = p
    return res


def header_finder(security):
    """find(NAME): the path of the public header NAME of Security.framework, or None."""
    root = os.path.join(security, "header_symlinks")
    if os.path.isdir(os.path.join(root, "macOS", "Security")):
        dirs = [root + "/macOS/Security", root + "/Security"]

        def find(n):
            for d in dirs:
                p = os.path.join(d, n)
                if os.path.exists(p):
                    return p
            return None
        return find
    pub = public_headers(os.path.join(security, "Security.xcodeproj"), MACOS_TARGET)
    return lambda n: pub[n] if n in pub and os.path.isfile(pub[n]) else None


def copy_headers(security, dest):
    find = header_finder(security)
    seen, q = [], list(ENTRY_POINTS)
    while q:
        n = q.pop()
        p = find(n)
        if n in seen or not p:
            continue
        seen.append(n)
        shutil.copyfile(p, os.path.join(dest, n))     # follows the symlink
        with open(p, errors="replace") as f:
            q.extend(re.findall(r'#\s*include\s*<Security/([A-Za-z0-9_./]+)>', f.read()))
    return seen


def main(argv):
    p = argparse.ArgumentParser(prog="security_headers.py", description="The public headers of Security.framework.")
    p.add_argument("security", help="the clone of the Security project")
    p.add_argument("dest")
    a = p.parse_args(argv[1:])
    copy_headers(a.security, a.dest)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
