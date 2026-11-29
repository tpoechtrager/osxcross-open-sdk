#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""check_libraries.py [--macos RELEASE] SRC

Checks the values of data/libraries.txt and data/library-versions.txt for a macOS
release (default: the default release of data/releases.txt) against the sources of
its projects: SRC is the directory with the clones of that release (the src/ of the
work directory of a build).  For every library it looks for the lines of the project
that define install name and versions, with the values of the tables for the release
filled in, and prints what it does not find.  Every value of the tables (install name, current and
compatibility version) counts as checked only if a line that was found contains it (a check whose pattern
has no placeholder for it does not check it); the values without such a line are listed as "not checked".
A release with only the core SDK is
checked for the libraries of the core SDK.  Maintenance tool, run it for a new macOS
release; every difference must be understood (a release whose project sets other
versions gets a line in data/library-versions.txt).
"""
import argparse
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "helpers"))
from data_files import library_values, read_libraries, read_manifest, read_releases  # noqa: E402

# name: [check, ...]; a check is a list of alternatives (file below SRC, regular expression that must match a
# line), one of which must be found (the files of the projects differ between releases).  {current},
# {compat} and {install} are the values of the release (as regular expressions that match them literally).
CHECKS = {
    # (the projects of macOS 10.10 set INSTALL_PATH to $(INSTALL_PATH_ACTUAL))
    "libSystem.B": [[("Libsystem/Libsystem.xcconfig", r"^INSTALL_PATH(_ACTUAL)? = (\$\(SDK_INSTALL_ROOT\))?{installdir}$")],
                    [("Libsystem/Libsystem.xcconfig", r"^DYLIB_NAME_VERSION_SUFFIX = {ext}$"),
                     ("Libsystem/Libsystem.xcodeproj/project.pbxproj", r'PRODUCT_NAME = "\$\(TARGET_NAME\){ext}";')]],
    # (the libresolv of macOS 10.9 to 10.11 has the settings in libresolv.xcodeproj, before 10.14 it links no .tbd)
    "libresolv.9": [[("libresolv/xcodescripts/libresolv.xcconfig", r"^INSTALL_PATH(_ACTUAL)? = {installdir}$"),
                     ("libresolv/libresolv.xcodeproj/project.pbxproj", r"INSTALL_PATH = {installdir};")],
                    [("libresolv/xcodescripts/libresolv.xcconfig", r"^FRAMEWORK_VERSION = {ver}$"),
                     ("libresolv/libresolv.xcodeproj/project.pbxproj", r"path = lib{product}\.dylib;")],
                    [("libresolv/xcodescripts/links.sh", r"ln -s lib{product}\.(tbd|dylib)")]],
    "libiconv.2": [[("libiconv/libiconv.xcodeproj/project.pbxproj", r"DYLIB_CURRENT_VERSION = {current};")],
                   [("libiconv/libiconv.xcodeproj/project.pbxproj", r"DYLIB_COMPATIBILITY_VERSION = {compat};")],
                   [("libiconv/xcodeconfig/lib.xcconfig", r"^INSTALL_PATH(_ACTUAL)? = {installdir}$"),
                    ("libiconv/libiconv.xcodeproj/project.pbxproj", r"INSTALL_PATH = {installdir};")],
                   [("libiconv/libiconv.xcodeproj/project.pbxproj", r"PRODUCT_NAME = {product};")]],
    "libc++.1": [[("llvm-project/libcxx/test/libcxx/vendor/apple/system-install-properties.sh.cpp", r"{install}")],
                 [("llvm-project/libcxx/test/libcxx/vendor/apple/system-install-properties.sh.cpp",
                   r"compatibility version {compat}")]],
    "libc++abi": [[("llvm-project/libcxxabi/test/vendor/apple/system-install-properties.sh.cpp", r"{install}")],
                  [("llvm-project/libcxxabi/test/vendor/apple/system-install-properties.sh.cpp",
                    r"compatibility version {compat}")]],
    # (DYLIB_CURRENT_VERSION is $(RC_ProjectSourceVersion), the number of the tag that the build gets)
    "libstdc++.6.0.9": [[("libstdcxx/libstdcxx.xcodeproj/project.pbxproj", r'LD_DYLIB_INSTALL_NAME = "{install}";')],
                        [("libstdcxx/libstdcxx.xcodeproj/project.pbxproj", r"DYLIB_COMPATIBILITY_VERSION = {compat};")],
                        [("libstdcxx/libstdcxx.xcodeproj/project.pbxproj",
                          r'DYLIB_CURRENT_VERSION = "\$\(RC_ProjectSourceVersion\)";')],
                        [("libstdcxx/libstdcxx.xcodeproj/project.pbxproj", r'path = "libstdc\+\+\.6\.0\.9\.dylib";')]],
    # (PRODUCT_NAME = z.$(DYLIB_COMPATIBILITY_VERSION): the name has the compatibility version)
    "libz.1": [[("zlib/zlib.xcconfig", r"^INSTALL_PATH = {installdir}$")],
               [("zlib/zlib.xcconfig", r"^PRODUCT_NAME = z\.\$\(DYLIB_COMPATIBILITY_VERSION\)$")],
               [("zlib/zlib.xcconfig", r"^DYLIB_COMPATIBILITY_VERSION = {ver}$")],
               [("zlib/zlib.xcconfig", r"^DYLIB_CURRENT_VERSION = {current}$")],
               [("zlib/zlib.xcconfig", r"^DYLIB_COMPATIBILITY_VERSION = {compat}$")]],
    "libbz2.1.0": [[("bzip2/xcodeconfig/libs.xcconfig", r"^INSTALL_PATH = {installdir}$")],
                   [("bzip2/xcodeconfig/libs.xcconfig", r"^DYLIB_CURRENT_VERSION = {current}$")]],
    "libexpat.1": [[("expat/expat.xcodeproj/project.pbxproj", r"INSTALL_PATH = {installdir};")],
                   [("expat/expat.xcodeproj/project.pbxproj", r'PRODUCT_NAME = "?\$\(TARGET_NAME\){ext}"?;')],
                   [("expat/expat.xcodeproj/project.pbxproj", r"DYLIB_COMPATIBILITY_VERSION = {compat};")],
                   [("expat/expat.xcodeproj/project.pbxproj", r"DYLIB_CURRENT_VERSION = {current};")]],
    # (libffi-18.1 of macOS 10.14 sets no version: the current version is the tag, the compatibility
    # version the default 1)
    "libffi": [[("libffi/libffi.xcodeproj/project.pbxproj", r"DYLIB_COMPATIBILITY_VERSION = {compat};"),
                ("libffi/libffi.xcodeproj/project.pbxproj", r"(?s)\A(?!.*DYLIB_COMPATIBILITY_VERSION)")],
               [("libffi/libffi.xcodeproj/project.pbxproj", r"PRODUCT_NAME = {product};")],
               [("libffi/libffi.xcodeproj/project.pbxproj", r"INSTALL_PATH = {installdir};")]],
    "libedit.3": [[("libedit/xcodescripts/libedit.xcconfig", r"^DYLIB_COMPATIBILITY_VERSION = {compat}")],
                  [("libedit/xcodescripts/libedit.xcconfig", r"^DYLIB_CURRENT_VERSION = {current}")],
                  [("libedit/xcodescripts/libedit.xcconfig", r"^PRODUCT_NAME = {product}$")],
                  [("libedit/xcodescripts/libedit.xcconfig", r"^INSTALL_PATH = {installdir}$")]],
    "libxml2.2": [[("libxml2/Configurations/libxml2.xcconfig", r"^PRODUCT_NAME = lib{product}")],
                  [("libxml2/Configurations/libxml2.xcconfig", r"^INSTALL_PATH = {installdir}")],
                  [("libxml2/Configurations/libxml2.xcconfig", r"^DYLIB_COMPATIBILITY_VERSION = {compat}")],
                  [("libxml2/Configurations/libxml2.xcconfig", r"^DYLIB_CURRENT_VERSION = {current}")]],
    "libobjc.A": [[("objc4/objc.xcodeproj/project.pbxproj", r'INSTALL_PATH = "?(\$\(SYSTEM_PREFIX\))?{installdir}"?;')],
                  [("objc4/objc.xcodeproj/project.pbxproj", r"DYLIB_CURRENT_VERSION = {current};")],
                  [("objc4/objc.xcodeproj/project.pbxproj", r"PRODUCT_NAME = {product};")]],
    "libutil": [[("libutil/libutil.xcodeproj/project.pbxproj", r"INSTALL_PATH = {installdir};")],
                [("libutil/libutil.xcodeproj/project.pbxproj", r"path = lib{product}\.dylib;")],
                [("libutil/libutil.xcodeproj/project.pbxproj", r"DYLIB_COMPATIBILITY_VERSION = {compat};")],
                [("libutil/libutil.xcodeproj/project.pbxproj", r"DYLIB_CURRENT_VERSION = {current};")]],
    "libpcap.A": [[("libpcap/Makefile",
                    r"-compatibility_version {compat} -current_version {current} .*-install_name {install}")]],
    "libarchive.2": [[("libarchive/xcodeconfig/libs.xcconfig", r"^DYLIB_COMPATIBILITY_VERSION = {compat}")],
                     [("libarchive/xcodeconfig/libs.xcconfig", r"^DYLIB_CURRENT_VERSION = {current}")],
                     [("libarchive/libarchive.xcodeproj/project.pbxproj", r"path = lib{product}\.dylib;")],
                     [("libarchive/xcodeconfig/libs.xcconfig", r"^INSTALL_PATH = {installdir}$")]],
    "libpam.2": [[("OpenPAM/openpam.xcodeproj/project.pbxproj", r"DYLIB_COMPATIBILITY_VERSION = {compat};")],
                 [("OpenPAM/openpam.xcodeproj/project.pbxproj", r"PRODUCT_NAME = {product};")],
                 [("OpenPAM/openpam.xcodeproj/project.pbxproj", r"INSTALL_PATH = {installdir};")]],
    "libxslt.1": [[("libxslt/Configurations/libxslt.xcconfig", r"^PRODUCT_NAME = lib{product}")],
                  [("libxslt/Configurations/libxslt.xcconfig", r"^INSTALL_PATH = {installdir}")],
                  [("libxslt/Configurations/libxslt.xcconfig", r"^DYLIB_COMPATIBILITY_VERSION = {compat}")],
                  [("libxslt/Configurations/libxslt.xcconfig", r"^DYLIB_CURRENT_VERSION = {current}")]],
    "libexslt.0": [[("libxslt/Configurations/libexslt.xcconfig", r"^PRODUCT_NAME = lib{product}")],
                   [("libxslt/Configurations/libexslt.xcconfig", r"^INSTALL_PATH = {installdir}")],
                   [("libxslt/Configurations/libexslt.xcconfig", r"^DYLIB_COMPATIBILITY_VERSION = {compat}")],
                   [("libxslt/Configurations/libexslt.xcconfig", r"^DYLIB_CURRENT_VERSION = {current}")]],
    "libcurl.4": [[("curl/xcconfigs/libcurl-version.xcconfig", r"^CURL_LIBRARY_VERSION = 4")],
                  [("curl/xcconfigs/libcurl-version.xcconfig", r"^DYLIB_COMPATIBILITY_VERSION = {compat}")],
                  [("curl/xcconfigs/libcurl-version.xcconfig", r"^DYLIB_CURRENT_VERSION = {current}")]],
    # (the ncurses of macOS 10.15 and earlier has no Makefiles, only the config.status of its configure)
    "libncurses.5.4": [[("ncurses/ncurses/panel/Makefile",
                         r"-compatibility_version \$\{ABI_VERSION\} -current_version \$\{ABI_VERSION\}"),
                        ("ncurses/ncurses/configure",
                         r"-compatibility_version \$\{ABI_VERSION\} -current_version \$\{ABI_VERSION\}")],
                       [("ncurses/ncurses/panel/Makefile", r"^ABI_VERSION\s*=\s*{current}"),
                        ("ncurses/ncurses/config.status", r'^cf_cv_abi_version="{current}"')]],
    "liblzma.5": [[("xz/src/liblzma/Makefile.am", r"-version-info 5:8:0$")],
                  [("libarchive/libarchive.xcodeproj/project.pbxproj", r"liblzma\.(tbd|dylib) in Frameworks")]],
    "CoreFoundation": [[("CF/Makefile", r"-compatibility_version {compat} ")]],
    "DiskArbitration": [[("DiskArbitration/DiskArbitration.xcodeproj/project.pbxproj",
                          r"DYLIB_COMPATIBILITY_VERSION = {compat};")],
                        [("Security/OSX/libsecurity_translocate/lib/SecTranslocateDANotification.cpp", r"{install}")]],
    "SystemConfiguration": [[("configd/configd.xcodeproj/project.pbxproj", r"DYLIB_COMPATIBILITY_VERSION = {compat};")],
                            [("configd/configd.xcodeproj/project.pbxproj",
                              r"INSTALL_PATH = \"?\$\(SYSTEM_LIBRARY_DIR\)/Frameworks\"?;")]],
    "IOKit": [[("IOKitUser/IOKitUser.xcodeproj/project.pbxproj", r"DYLIB_CURRENT_VERSION = {current};")],
              [("IOKitUser/IOKitUser.xcodeproj/project.pbxproj", r"DYLIB_COMPATIBILITY_VERSION = {compat};")]],
    "Security": [[("Security/OSX/config/security_framework_macos.xcconfig", r"^FRAMEWORK_VERSION = A")],
                 [("Security/OSX/config/security_framework_macos.xcconfig", r"^DYLIB_COMPATIBILITY_VERSION = {compat}")]],
    # (the dyld of each release names the install name in another file)
    "Foundation": [[("dyld/cache_builder/NewSharedCacheBuilder.cpp", r"{install}"),
                    ("dyld/dyld3/shared-cache/update_dyld_shared_cache.cpp", r"{install}"),
                    ("dyld/dyld3/APIs.cpp", r"{install}"),
                    ("dyld/dyld3/shared-cache/SharedCacheBuilder.cpp", r"{install}"),
                    ("dyld/cache-builder/SharedCacheBuilder.cpp", r"{install}")]],
    "CoreServices": [[("CF/CFUtilities.c", r"/System/Library/Frameworks/CoreServices\.framework/Versions/A/Frameworks/")],
                     [("Security/OSX/libsecurity_translocate/lib/SecTranslocateLSNotification.cpp",
                       r"/System/Library/Frameworks/CoreServices\.framework/Versions/A/Frameworks/")]],
}
# the libraries of the core SDK (--core): the others are checked only for a release with a full SDK
CORE = {"libSystem.B", "libresolv.9", "libiconv.2", "libc++.1", "libc++abi", "libstdc++.6.0.9"}
# the libraries that only the releases whose manifest has the project have (libstdc++: macOS 10.9 to 10.13)
PROJECT_OF = {"libstdc++.6.0.9": "libstdcxx"}


def tag_number(tag):
    """The version of a tag number as lib/common.sh (tag_version) takes it: at most three components, and a
    component above 255 after the first one ends it ("58286.270.3.0.1" gives "58286")."""
    parts = tag.split(".")
    res = parts[:1]
    for p in parts[1:3]:
        if not p.isdigit() or int(p) > 255:
            break
        res.append(p)
    return ".".join(res)


def tag_numbers(release):
    """{project: number of its tag} of the manifest of RELEASE (for tag:<project>)"""
    path = os.path.join(ROOT, "data", "manifests", "macos-%s.txt" % release.replace(".", ""))
    rows = read_manifest(path)[0]
    return {r[0]: tag_number(r[1][len(r[0]) + 1:]) for r in rows if r[1].startswith(r[0] + "-")}


# what a placeholder of a pattern checks: the install name needs a "dir" and a "name" placeholder (or {install})
USES = {"{install}": ("install",), "{installdir}": ("dir",), "{product}": ("name",), "{ext}": ("name",),
        "{ver}": ("name",), "{current}": ("current",), "{compat}": ("compat",)}


def placeholders(rx):
    return [k for k in USES if k in rx]


def name_parts(install):
    """(directory, product, ext, ver) of an install name like /usr/lib/libz.1.dylib"""
    d, base = os.path.split(install)
    prod = base[3:] if base.startswith("lib") else base
    if prod.endswith(".dylib"):
        prod = prod[:-6]
    ext = prod[prod.index("."):] if "." in prod else ""
    return d, prod, ext, ext[1:]


def check(src, release, notes=None):
    """The differences (lines of text) between the tables and the sources SRC of RELEASE.  Into the list NOTES
    go the values that no check compares ("library: what")."""
    data = os.path.join(ROOT, "data")
    rels = {r[0]: r for r in read_releases(os.path.join(data, "releases.txt"))}
    if release not in rels:
        return ["unknown release %s (data/releases.txt)" % release]
    tags = tag_numbers(release)
    full = "full" in rels[release][2]
    res = []
    for name, checks in sorted(CHECKS.items()):
        if not full and name not in CORE:
            continue
        if name in PROJECT_OF and PROJECT_OF[name] not in tags:
            continue
        install, current, compat = library_values(data, name, release)
        if current.startswith("tag:"):
            current = tags.get(current[4:], current)
        d, prod, ext, ver = name_parts(install)
        vals = {"install": install, "current": current, "compat": compat, "installdir": d, "product": prod,
                "ext": ext, "ver": ver}
        done = set()
        for alts in checks:
            found, why = False, []
            for rel, rx0 in alts:
                rx = rx0
                for k, v in vals.items():
                    rx = rx.replace("{%s}" % k, re.escape(v))
                try:
                    with open(os.path.join(src, rel), errors="replace") as f:
                        text = f.read()
                except OSError:
                    why.append("missing file %s" % rel)
                    continue
                if re.search(rx, text, re.M):
                    found = True
                    for k in placeholders(rx0):
                        done.update(USES[k])
                    break
                why.append("no line /%s/ in %s" % (rx, rel))
            if not found:
                res.append("%s: %s" % (name, "; or ".join(why)))
        if notes is not None:
            if not ({"install"} <= done or {"dir", "name"} <= done):
                notes.append("%s: install name %s" % (name, install))
            if "current" not in done:
                notes.append("%s: current version %s" % (name, current))
            if "compat" not in done:
                notes.append("%s: compatibility version %s" % (name, compat))
    if notes is not None:
        for name in sorted(read_libraries(os.path.join(data, "libraries.txt"))):
            if name not in CHECKS and (full or name in CORE) and not (name in PROJECT_OF and PROJECT_OF[name] not in tags):
                notes.append("%s: no check (install name, current and compatibility version)" % name)
    return res


def main(argv):
    p = argparse.ArgumentParser(prog="check_libraries.py", description="Check data/libraries.txt against the sources.")
    p.add_argument("src", help="the directory with the clones of the release (the src/ of a work directory)")
    p.add_argument("--macos", help="the release (default: the default release of data/releases.txt)")
    a = p.parse_args(argv[1:])
    release = a.macos or next(r[0] for r in read_releases(os.path.join(ROOT, "data", "releases.txt")) if r[6])
    notes = []
    res = check(a.src, release, notes)
    for line in res:
        print(line)
    for line in notes:
        print("not checked: " + line)
    print("macOS %s: %d differences, %d values not checked" % (release, len(res), len(notes)))
    return 1 if res else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
