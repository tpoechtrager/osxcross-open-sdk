# SPDX-License-Identifier: GPL-2.0-only
"""Readers of the files of data/ (the shell has the same readers in
lib/common.sh and lib/fetch.sh).  "#" starts a comment in every file; empty
lines are skipped."""
import filecmp
import os


def lines(path):
    """The fields of every line of a data file, without comments and empty lines."""
    res = []
    with open(path) as f:
        for line in f:
            w = line.split("#", 1)[0].split()
            if w:
                res.append(w)
    return res


def read_symbols(path):
    """A symbol list (data/symbols/*.txt, export lists): one name per line."""
    return [w[0] for w in lines(path)]


def read_manifest(path):
    """A manifest of data/manifests/: ([(project, tag, commit, origin...)], (url, sha256) of
    sqlite or None).  A file of "<project> <tag>" lines gives rows of two fields.  The xz
    line is read by read_manifest_xz."""
    rows, sqlite = [], None
    for w in lines(path):
        if w[0] == "sqlite":
            sqlite = (w[1], w[2])
        elif w[0] == "xz":
            continue
        elif len(w) >= 2:
            rows.append(w)
    return rows, sqlite


def read_manifest_xz(path):
    """The xz line of a manifest: (git url, tag, commit) or None."""
    for w in lines(path):
        if w[0] == "xz":
            return (w[1], w[2], w[3])
    return None


def read_libcxx_versions(path):
    """data/libcxx-versions.txt: {LLVM release: commit of the tag}."""
    return {w[1]: w[2] for w in lines(path) if w[0] == "llvm" and len(w) == 3}


def read_releases(path):
    """data/releases.txt: [(release, libc++, [variants], ProductBuildVersion or "", lowest deployment target,
    [architectures], default?, [variants of --release])]."""
    res = []
    for w in lines(path):
        res.append((w[0], w[1], w[2].split(","), "" if w[3] == "-" else w[3], w[4], w[5].split(","), w[7:] == ["default"],
                    [] if w[6] == "-" else w[6].split(",")))
    return res


def read_own_files(path):
    """data/own-files.txt: [(path in the SDK, all or full, written, copied or fallback, note or "")]."""
    return [tuple(w[:3]) + (" ".join(w[3:]),) for w in lines(path)]


def own_files_of(path, headers, sdk, variant):
    """The own files that the SDK of VARIANT (core or full) has: [(path, note)].  A fallback
    file counts only if the SDK has the copy of data/headers/ (HEADERS), not the file of a project;
    a copied file only if the SDK has it (an older release leaves some out, see lib/headers.sh).
    An SDK without usr/include (a test) counts every copied file."""
    res = []
    for p, var, how, note in read_own_files(path):
        if var != "all" and var != variant:
            continue
        if how == "fallback":
            f = os.path.join(sdk, p)
            if not (os.path.isfile(f) and filecmp.cmp(f, os.path.join(headers, p), shallow=False)):
                continue
        elif how == "copied" and os.path.isdir(os.path.join(sdk, "usr", "include")) and not os.path.isfile(os.path.join(sdk, p)):
            continue
        res.append((p, note))
    return res


def read_libraries(path):
    """data/libraries.txt: {name: (install name, current, compatibility, source)}."""
    res = {}
    for w in lines(path):
        if len(w) >= 4:
            res[w[0]] = (w[1], w[2], w[3], " ".join(w[4:]))
    return res


def read_library_versions(path):
    """data/library-versions.txt: {(name, release): (current, compatibility, source)}."""
    res = {}
    for w in lines(path):
        if len(w) >= 4:
            for r in w[1].split(","):
                res.setdefault((w[0], r), (w[2], w[3], " ".join(w[4:])))
    return res


def library_values(data, name, release):
    """(install name, current, compatibility version) of the library NAME in RELEASE: the line of
    data/library-versions.txt (in the directory DATA) for the release, else that of data/libraries.txt."""
    install, current, compat, _ = read_libraries(os.path.join(data, "libraries.txt"))[name]
    current, compat, _ = read_library_versions(os.path.join(data, "library-versions.txt")).get(
        (name, release), (current, compat, ""))
    return install, current, compat
