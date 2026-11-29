#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""manifest.py: maintenance of data/manifests/ and data/libcxx-versions.txt.

The generator clones only what a manifest lists, and checks that every clone
is at the commit of the manifest.  This tool makes and checks manifests; the
generator itself never runs it.

  manifest.py --new VERSION [--tag TAG] [--page NAME]... [--devtools NAME] [--core] [--add PROJECT]...
              [--base FILE] [--release-json FILE] [--out FILE]
      Write the manifest of macOS VERSION (for example 26.6).  The sqlite
      and xz lines are those of the base manifest (of the newest manifest if
      the base is a list of "<project> <tag>" lines).  The tags come
      from release.json of the tag macos-<VERSION without the dot> (or --tag:
      the newest point release of old releases, macos-10136 or os-x-1095) in
      github.com/apple-oss-distributions/distribution-macOS (or from
      --release-json); projects that release.json does not list (Libm,
      libunwind, cctools, CF, CarbonHeaders, developer_cmds) keep the tag of
      the base manifest (default: the newest file of data/manifests/, or a
      file of "<project> <tag>" lines).  AvailabilityVersions keeps the tag of
      the base before tag 135, which has no DSL.  The commit of every tag
      is asked with git ls-remote.
      Old releases (macOS 10.9 to 10.15): --tag names the tag of the newest point release (os-x-1095,
      macos-10136).  A project that release.json lacks gets its tag from the archived pages of
      opensource.apple.com (AGENTS.md: only after asking the user): --devtools NAME (developer-tools-94:
      cctools and developer_cmds of an Xcode of the release's time, see docs/SOURCES.md), then --page NAME (os-x-1095, macos-10136; repeat it for
      earlier point releases, tried in the order given), then the tag of the base.  --core keeps only the
      projects that the core SDK uses; --omit PROJECT leaves one out; --earlier TAG reads release.json of
      an earlier point release; --first PROJECT=TAG gives the first published tag of a project that the
      release has no tag of (newer than the release); --add PROJECT adds a project of release.json or of a
      page (libstdcxx; Csu for macOS 10.9 to 10.15 and keymgr for 10.9 to 10.15, whose release.json has them);
      --pin PROJECT=TAG takes TAG instead of the tag of release.json, for a project whose tag of the release
      lacks a file that the SDK needs (mDNSResponder of macOS 13.3 has no dns_sd.h: the tag of 13.2;
      docs/SOURCES.md says why).  The origin of a tag is release, devtools, earlier, page, first, fixed
      or pinned.
  manifest.py --check VERSION
      Ask git ls-remote again and report every tag (xz too) that no longer
      points to the commit of the manifest.
  manifest.py --llvm VERSION
      Print the line "llvm VERSION COMMIT" for data/libcxx-versions.txt.

Line format of a manifest (the generator reads the first three fields):
    <project> <tag> <commit> <release|fixed>
    sqlite <url> <sha256>
    xz <git url> <tag> <commit>
"""
import argparse
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlopen

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "helpers"))
from data_files import read_manifest, read_manifest_xz  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFESTS = os.path.join(ROOT, "data", "manifests")
OSS = "https://github.com/apple-oss-distributions/"
RELEASE_URL = ("https://raw.githubusercontent.com/apple-oss-distributions/"
               "distribution-macOS/%s/release.json")


def die(msg):
    sys.stderr.write("manifest.py: %s\n" % msg)
    sys.exit(1)


def ls_remote(url, ref):
    """The commit of the tag ref (annotated tags: the commit they point to)."""
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    out = subprocess.run(
        ["git", "ls-remote", url, "refs/tags/%s" % ref, "refs/tags/%s^{}" % ref,
         "refs/heads/%s" % ref],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True, env=env)
    if out.returncode != 0:
        die("git ls-remote %s failed: %s" % (url, out.stderr.strip()))
    tag = peeled = None
    for line in out.stdout.splitlines():
        sha, name = line.split()
        if name == "refs/heads/%s" % ref:
            die("%s has a branch and a tag named %s (git clone --branch is ambiguous)" % (url, ref))
        if name.endswith("^{}"):
            peeled = sha
        else:
            tag = sha
    if tag is None:
        die("%s has no tag %s" % (url, ref))
    return peeled or tag


def read_projects(path):
    """[(project, tag, rest...)] of a manifest or of a list of "name tag" lines."""
    return read_manifest(path)[0]


def newest_manifest():
    names = sorted(
        (n for n in os.listdir(MANIFESTS) if re.match(r"macos-\d+\.txt$", n)),
        key=lambda n: int(n[6:-4]))
    if not names:
        die("no manifest in %s; give --base" % MANIFESTS)
    return os.path.join(MANIFESTS, names[-1])


def macos_dir(version):
    return "macos-%s" % version.replace(".", "")


PAGE_URL = "https://web.archive.org/web/2020/https://opensource.apple.com/release/%s.html"
# the projects that the core SDK uses (lib/headers.sh, host.sh, stubs.sh, helpers/libsystem_syms.py)
# (Csu and keymgr are not in it: only macOS 10.9 to 10.15 need them, manifest.py --add)
CORE_PROJECTS = """AvailabilityVersions Libc Libinfo Libm Libnotify Librpcsvc Libsystem architecture bootstrap_cmds
copyfile cctools libiconv dyld libclosure libdispatch libmalloc libplatform libpthread libresolv libunwind objc4
removefile syslog xnu developer_cmds""".split()


PAGE_DIR = None  # --page-dir: saved copies NAME.html of the pages


def read_page(name):
    """{project: tag} of an archived release page of opensource.apple.com"""
    url = PAGE_URL % name
    try:
        if PAGE_DIR and os.path.isfile(os.path.join(PAGE_DIR, name + ".html")):
            with open(os.path.join(PAGE_DIR, name + ".html"), "rb") as f:
                html = f.read().decode("utf-8", "replace")
        else:
            html = urlopen(url, timeout=120).read().decode("utf-8", "replace")
    except Exception as e:  # noqa: BLE001
        die("cannot read %s: %s" % (url, e))
    res = {}
    for proj, tag in re.findall(r"/source/([A-Za-z0-9_+.-]+)/([A-Za-z0-9_+.-]+)/", html):
        if tag.startswith(proj + "-") and proj not in res:
            res[proj] = tag
    return res


def read_release_tags(tag):
    """{project: tag} of release.json of a tag of distribution-macOS"""
    url = RELEASE_URL % tag
    try:
        data = json.loads(urlopen(url, timeout=60).read().decode("utf-8"))
    except Exception as e:  # noqa: BLE001
        die("cannot read %s: %s" % (url, e))
    return {p["project"]: p["tag"] for p in data["projects"]}


def header_lines(version, tag, devtools, pages, base, earlier, pinned):
    """The comment lines at the top of a manifest, up to the line that names the columns"""
    return ["# osxcross-open-sdk: pinned sources for macOS %s" % version,
            "# release: tag from release.json of distribution-macOS %s; devtools: from the archived page %s of"
            % (tag, devtools or "-"),
            "# opensource.apple.com (cctools, developer_cmds); page: from the archived page(s) %s; fixed: in none of them,"
            % (" ".join(pages) or "-"),
            "# the tag of the base manifest %s; earlier: release.json of the earlier releases %s."
            % (os.path.basename(base), " ".join(earlier) or "-"),
            ] + (["# pinned: chosen instead of the tag of release.json (docs/SOURCES.md says why)."] if pinned else []) + [
            "# <project> <tag> <commit> <origin>"]


def cmd_new(version, base, release_json, out, tag=None, pages=(), devtools=None, core=False, add=(), earlier=(), omit=(),
            first=(), pin=()):
    first = dict(f.split("=", 1) for f in first)
    pin = dict(f.split("=", 1) for f in pin)
    base = base or newest_manifest()
    sqlite, xz = read_manifest(base)[1], read_manifest_xz(base)
    if sqlite is None or xz is None:
        # a base of "<project> <tag>" lines: the sqlite and xz lines of the newest manifest
        newest = newest_manifest()
        sqlite, xz = read_manifest(newest)[1], read_manifest_xz(newest)
        if sqlite is None or xz is None:
            die("neither %s nor %s has a sqlite and an xz line" % (base, newest))
    if release_json:
        with open(release_json) as f:
            data = json.load(f)
        rel = {p["project"]: p["tag"] for p in data["projects"]}
    else:
        rel = read_release_tags(tag or macos_dir(version))
    names = [row[0] for row in read_projects(base)]
    if core:
        names = [n for n in names if n in CORE_PROJECTS]
    names = [n for n in names if n not in omit]
    names += [n for n in add if n not in names]
    base_tags = {row[0]: row[1] for row in read_projects(base)}
    dev = read_page(devtools) if devtools else {}
    # where a tag comes from, tried in this order (the origin column of the manifest)
    sources = ([("pinned", pin), ("release", rel), ("devtools", {n: dev[n] for n in ("cctools", "developer_cmds") if n in dev})]
               + [("earlier", read_release_tags(n)) for n in earlier]
               + [("page", read_page(n)) for n in pages]
               + [("first", first), ("fixed", base_tags)])
    rows = []
    for name in names:
        new, origin = next(((t[name], o) for o, t in sources if t.get(name)), (None, None))
        if new is None:
            die("no tag for %s" % name)
        if name == "AvailabilityVersions":
            # before tag 135 there is no DSL, only a Perl script and a fixed header
            m = re.match(r"AvailabilityVersions-(\d+)", new)
            if not m or int(m.group(1)) < 135:
                new, origin = base_tags[name], "fixed"
        rows.append((name, new, origin))
    with ThreadPoolExecutor(max_workers=8) as ex:
        commits = list(ex.map(lambda r: ls_remote(OSS + r[0], r[1]), rows))
    text = header_lines(version, tag or macos_dir(version), devtools, pages, base, earlier, bool(pin))
    for (name, tag, origin), commit in zip(rows, commits):
        text.append("%s %s %s %s" % (name, tag, commit, origin))
    text.append("# sqlite: <url> <sha256 of the archive>")
    text.append("sqlite %s %s" % sqlite)
    text.append("# xz (liblzma): <git url> <tag> <commit>")
    text.append("xz %s %s %s" % xz)
    out = out or os.path.join(MANIFESTS, macos_dir(version) + ".txt")
    with open(out, "w") as f:
        f.write("\n".join(text) + "\n")
    print("wrote %s (%d projects)" % (out, len(rows)))


def cmd_check(version):
    path = os.path.join(MANIFESTS, macos_dir(version) + ".txt")
    rows = [(OSS + r[0], r[0], r[1], r[2]) for r in read_projects(path) if len(r) >= 3]
    xz = read_manifest_xz(path)
    if xz:
        rows.append((xz[0], "xz", xz[1], xz[2]))
    with ThreadPoolExecutor(max_workers=8) as ex:
        commits = list(ex.map(lambda r: ls_remote(r[0], r[2]), rows))
    bad = 0
    for r, c in zip(rows, commits):
        if c != r[3]:
            print("CHANGED %s %s: manifest %s, now %s" % (r[1], r[2], r[3], c))
            bad += 1
    print("%d of %d tags changed" % (bad, len(rows)))
    return 1 if bad else 0


def cmd_llvm(version):
    print("llvm %s %s" % (version, ls_remote("https://github.com/llvm/llvm-project", "llvmorg-" + version)))


def main(argv):
    p = argparse.ArgumentParser(prog="manifest.py", description="Maintenance of data/manifests/.",
                                epilog="See the comment at the top of the file.")
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--new", action="store_const", const="new", dest="mode")
    mode.add_argument("--check", action="store_const", const="check", dest="mode")
    mode.add_argument("--llvm", action="store_const", const="llvm", dest="mode")
    p.add_argument("version")
    p.add_argument("--base")
    p.add_argument("--release-json")
    p.add_argument("--page", action="append", default=[], help="an archived release page (os-x-1095), repeatable")
    p.add_argument("--devtools", help="an archived developer-tools page (developer-tools-94)")
    p.add_argument("--page-dir", help="a directory with saved copies NAME.html of the archived pages")
    p.add_argument("--earlier", action="append", default=[], help="a tag of an earlier point release (release.json is read), repeatable")
    p.add_argument("--omit", action="append", default=[], help="a project that the release does not have (libplatform before 10.12)")
    p.add_argument("--first", action="append", default=[], metavar="PROJECT=TAG", help="the first published tag of a project that the release has no tag of (origin first: newer than the release)")
    p.add_argument("--pin", action="append", default=[], metavar="PROJECT=TAG", help="TAG instead of the tag of release.json (origin pinned)")
    p.add_argument("--core", action="store_true", help="only the projects of the core SDK")
    p.add_argument("--add", action="append", default=[], help="a project to add (libstdcxx)")
    p.add_argument("--tag", help="the tag of distribution-macOS (default macos-VERSION without the dot)")
    p.add_argument("--out")
    a = p.parse_args(argv[1:])
    global PAGE_DIR
    PAGE_DIR = a.page_dir
    if a.mode == "new":
        cmd_new(a.version, a.base, a.release_json, a.out, a.tag, a.page, a.devtools, a.core, a.add, a.earlier, a.omit, a.first, a.pin)
    elif a.mode == "check":
        return cmd_check(a.version)
    else:
        cmd_llvm(a.version)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
