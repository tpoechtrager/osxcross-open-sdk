# SPDX-License-Identifier: GPL-2.0-only
"""What the symbol scans (libsystem_syms.py, header_syms.py) share: the clang command line
prefix (the target of the scans) and the test of a declaration.

Clang 17 and later define __ENVIRONMENT_OS_VERSION_MIN_REQUIRED__ for the
target, which AvailabilityInternal.h (from Apple's open source release of
the headers) uses for __MAC_OS_X_VERSION_MIN_REQUIRED. Older clang only
defines __ENVIRONMENT_MAC_OS_X_VERSION_MIN_REQUIRED__; the missing macro reads
as 0 and headers such as dirent.h then take their "before macOS 10.8" branch
(dirfd as a macro, no declaration), so the symbol would be lost. The macro is
defined here with the value of the target when the clang in use lacks it.

The clang of FreeBSD and OpenBSD lacks some of the headers that a clang provides
itself (stdbool.h, stdarg.h, float.h; the system's own are in /usr/include, which -isysroot
hides), but the headers of the SDK include them (mach/vm_statistics.h, mach/mach_init.h, CoreFoundation.h).
Then the definitions of ISO C99 (7.16, 7.15, 5.2.4.2.2) are supplied in a directory of their own."""
import atexit
import os
import re
import shutil
import subprocess
import tempfile


# The platform of the scans: macos, ios or ios-simulator (configure).  For iOS the release is the iOS version, which
# is the macOS version in the releases that the generator makes iOS SDKs for (26.x).
SCAN_OS = "macos"

# The platforms of the scans: name -> (the OS of the clang triple, the environment suffix, the name of the platform in
# the availability attributes of the AST dump, the scan target).  The scan targets are the versions of the platform
# in the DSL of AvailabilityVersions group of macOS 14.0 (iOS 17.0, tvOS 17.0, watchOS 10.0, visionOS 1.0; a choice, like the
# macOS one: the target selects branches of the headers).
PLATFORMS = {
    "ios": ("ios", "", "ios", "17.0"),
    "ios-simulator": ("ios", "-simulator", "ios", "17.0"),
    "tvos": ("tvos", "", "tvos", "17.0"),
    "tvos-simulator": ("tvos", "-simulator", "tvos", "17.0"),
    "watchos": ("watchos", "", "watchos", "10.0"),
    "watchos-simulator": ("watchos", "-simulator", "watchos", "10.0"),
    "xros": ("xros", "", "xros", "1.0"),
    "xros-simulator": ("xros", "-simulator", "xros", "1.0"),
}
OS_CHOICES = ("macos",) + tuple(PLATFORMS)


def configure(os_name):
    """Set the platform of the scans (header_syms.py and libsystem_syms.py --os)."""
    global SCAN_OS
    if os_name not in OS_CHOICES:
        raise SystemExit("clang_scan.py: unknown platform %s" % os_name)
    SCAN_OS = os_name


def scan_target(release):
    """The deployment target of the scans for the SDK of the macOS release RELEASE.  The target selects the
    branches of headers that test it (__MAC_OS_X_VERSION_MIN_REQUIRED: dirent.h declares dirfd as a function
    only from macOS 10.8 on, ncurses.h of macOS 15.5 and later chooses the names of its functions by the target).
      - before macOS 11: the release itself;
      - from macOS 11 on: 14.0, the target that the lists of the first releases of the generator (14.3 and later)
        were made with.  The lists of 11.3 to 14.3 are the same with the release itself as the target (a
        comparison of the SDKs made both ways); those of 15.5 and later are not (libcurses).
    tests/sdk-check.py compiles the headers with the same target."""
    if SCAN_OS != "macos":
        # the platform's scan target, or the SDK's version if that is older (--ios-version)
        default = PLATFORMS[SCAN_OS][3]
        return release if release_key(release) < release_key(default) else default
    return "14.0" if release_key(release) >= (11, 0) else release


def min_required_value(version):
    """__MAC_OS_X_VERSION_MIN_REQUIRED as clang defines it for the target VERSION (LLVM's
    clang/lib/Basic/Targets/OSTargets.cpp, getDarwinDefines): 10.9 is 1090 (four digits before
    macOS 10.10: major, minor and patch level 0-9), 10.10 and later 101000 (two digits each)."""
    v = [int(x) for x in (version.split(".") + ["0", "0"])[:3]]
    if v[:2] < [10, 10]:
        return "%d%d%d" % (v[0], v[1], min(v[2], 9))
    return "%d%02d%02d" % tuple(v)


def float_h():
    """float.h of ISO C99/C11 5.2.4.2.2: every macro is clang's predefined __NAME__ of the type
    (HAS_SUBNORM is HAS_DENORM and TRUE_MIN is DENORM_MIN there)."""
    names = ("MANT_DIG", "DIG", "MIN_EXP", "MIN_10_EXP", "MAX_EXP", "MAX_10_EXP", "MAX", "EPSILON", "MIN",
             "HAS_SUBNORM", "TRUE_MIN")
    predefined = {"HAS_SUBNORM": "HAS_DENORM", "TRUE_MIN": "DENORM_MIN"}
    out = ["#define FLT_RADIX __FLT_RADIX__\n#define FLT_EVAL_METHOD __FLT_EVAL_METHOD__\n#define FLT_ROUNDS 1\n"
           "#define DECIMAL_DIG __DECIMAL_DIG__\n"]
    for pre, typ in (("FLT", "FLT"), ("DBL", "DBL"), ("LDBL", "LDBL")):
        out += ["#define %s_%s __%s_%s__\n" % (pre, n, typ, predefined.get(n, n)) for n in names]
        out.append("#define %s_DECIMAL_DIG __%s_DECIMAL_DIG__\n" % (pre, typ))
    return "".join(out)


# the headers of the C standard that a freestanding compiler provides, by name
FALLBACK_HEADERS = {
    "float.h": float_h(),
    "stdbool.h": "#ifndef __cplusplus\n#define bool _Bool\n#define true 1\n#define false 0\n#endif\n"
                 "#define __bool_true_false_are_defined 1\n",
    "stdarg.h": "typedef __builtin_va_list va_list;\n"
                "#define va_start(ap, param) __builtin_va_start(ap, param)\n"
                "#define va_end(ap) __builtin_va_end(ap)\n"
                "#define va_arg(ap, type) __builtin_va_arg(ap, type)\n"
                "#define va_copy(dest, src) __builtin_va_copy(dest, src)\n",
}
_FALLBACK_DIR = None


def lacks_header(clang, target, name):
    """True if clang does not find <NAME> with a sysroot that has no headers."""
    empty = tempfile.mkdtemp(prefix="open-sdk-")
    try:
        r = subprocess.run([clang, "-target", target, "-isysroot", empty, "-fsyntax-only", "-x", "c", "-"],
                           input="#include <%s>\n" % name, capture_output=True, text=True)
    finally:
        shutil.rmtree(empty)
    return r.returncode != 0


def fallback_dir(clang, target):
    """A directory with the headers of FALLBACK_HEADERS that clang lacks (removed at exit),
    or None if it has them all."""
    global _FALLBACK_DIR
    if _FALLBACK_DIR is None:
        missing = [n for n in sorted(FALLBACK_HEADERS) if lacks_header(clang, target, n)]
        _FALLBACK_DIR = tempfile.mkdtemp(prefix="open-sdk-cstd-") if missing else ""
        if missing:
            atexit.register(shutil.rmtree, _FALLBACK_DIR, True)
        for n in missing:
            with open(os.path.join(_FALLBACK_DIR, n), "w") as f:
                f.write(FALLBACK_HEADERS[n])
    return _FALLBACK_DIR or None


def target_args(clang, arch, release):
    """the arguments of clang for the scans of ARCH in the SDK of the macOS release RELEASE (scan_target)"""
    version = scan_target(release)
    target = arch + "-apple-macosx" + version
    if SCAN_OS != "macos":
        target = "%s-apple-%s%s%s" % (arch, PLATFORMS[SCAN_OS][0], version, PLATFORMS[SCAN_OS][1])
    r = subprocess.run([clang, "-target", target, "-dM", "-E", "-x", "c", "/dev/null"],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit("clang_scan.py: %s -dM -E failed:\n%s" % (clang, r.stderr[:2000]))
    args = ["-target", target]
    d = fallback_dir(clang, target)
    if d:
        args += ["-isystem", d]
    if SCAN_OS != "macos" and "__ENVIRONMENT_OS_VERSION_MIN_REQUIRED__" not in r.stdout:
        raise SystemExit("clang_scan.py: the scans of an embedded platform need Clang 17 or newer (__ENVIRONMENT_OS_VERSION_MIN_REQUIRED__)")
    if "__ENVIRONMENT_OS_VERSION_MIN_REQUIRED__" not in r.stdout:
        args.append("-D__ENVIRONMENT_OS_VERSION_MIN_REQUIRED__=" + min_required_value(version))
    return args


def release_key(version):
    """(major, minor) of a macOS version such as "10.15" or "10.15.4": a release counts with its
    point releases (the manifest of macOS 10.15 has the tags of 10.15.6).  10.16 is 11.0 (Clang 12 and
    later write it so)."""
    v = tuple(int(x) for x in (version.split(".") + ["0"])[:2])
    return (11, 0) if v == (10, 16) else v


# A top-level node of clang's text AST dump ("|-FunctionDecl 0x..." or "`-VarDecl 0x...") and an
# availability attribute directly below one ("| `-AvailabilityAttr 0x... <range> [Inherited] [Implicit]
# macos 11.0 ...").
_TEXT_TOP = re.compile(r"[|`]-[A-Za-z]")
_TEXT_AVAIL = re.compile(r"[| ] [|`]-AvailabilityAttr 0x[0-9a-f]+ ")


def _skip_range(s):
    """S without the source range at its start ("<col:35, col:69>", "<<invalid sloc>>",
    "<<scratch space>:2:1, col:5>": the angle brackets nest)."""
    if not s.startswith("<"):
        return s
    depth = 0
    for i, c in enumerate(s):
        depth += {"<": 1, ">": -1}.get(c, 0)
        if depth == 0:
            return s[i + 1:]
    return ""


def _scan_platform():
    """The names of the platform of the scans in availability attributes"""
    return ("macos", "macosx") if SCAN_OS == "macos" else (PLATFORMS[SCAN_OS][2],)


def _availability_words(text_dump, platforms):
    """For each top-level node of a text AST dump (clang -Xclang -ast-dump), in the order of the nodes: the
    availability attributes of PLATFORMS, each as the list of its words from the platform on."""
    res = []
    for line in text_dump.splitlines():
        if _TEXT_TOP.match(line):
            res.append([])
            continue
        m = _TEXT_AVAIL.match(line) if res else None
        if m:
            words = _skip_range(line[m.end():]).split()
            while words and words[0] in ("Inherited", "Implicit"):
                words.pop(0)
            if words and words[0] in platforms:
                res[-1].append(words)
    return res


def unavailable(text_dump):
    """Is each top-level node of a text AST dump unavailable on the platform of the scans and on iOS (always False
    for macOS)?  These are the interfaces that only macOS has (NSAddImage, wordexp).  What only tvOS or watchOS
    prohibits (fork, mach_msg) stays.  Chosen by the generator: a header shows the prohibition, not what
    libSystem exports there."""
    if SCAN_OS == "macos":
        return [False] * len(_availability_words(text_dump, ()))
    platforms = {"ios", PLATFORMS[SCAN_OS][2]}
    return [{words[0] for words in attrs if "Unavailable" in words} == platforms
            for attrs in _availability_words(text_dump, platforms)]


def macos_introduced(text_dump):
    """The macOS release that each top-level node of a text AST dump (clang -Xclang -ast-dump) is
    introduced in by its availability attribute, as release_key, in the order of the nodes
    (None: no such attribute).  The JSON dump of Clang before 22 does not have the arguments of an
    attribute; the text dump of the same command line has the same nodes in the same order."""
    res = []
    for attrs in _availability_words(text_dump, _scan_platform()):
        res.append(None)
        for words in attrs:
            if len(words) >= 2 and re.match(r"\d+(\.\d+)*$", words[1]) and words[1] != "0":
                res[-1] = release_key(words[1])
    return res


def not_in_release(clang, cmd, nodes, release):
    """For every top-level node of the JSON dump NODES of clang's command line CMD (without the
    -ast-dump option): is it unavailable on the platform, or introduced in a macOS release after RELEASE
    (its availability attribute)?  Such a declaration came into a header of an older release from a newer source
    (a fixed tag, an added patch); the release does not have it."""
    r = subprocess.run([clang] + cmd + ["-fno-color-diagnostics", "-Xclang", "-ast-dump"],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit("clang_scan.py: the text AST dump failed:\n%s" % r.stderr[:3000])
    intro = macos_introduced(r.stdout)
    if len(intro) != len(nodes):
        raise SystemExit("clang_scan.py: the text AST dump has %d top-level nodes, the JSON dump %d"
                         % (len(intro), len(nodes)))
    rel = release_key(release)
    return [gone or (v is not None and v > rel) for v, gone in zip(intro, unavailable(r.stdout))]


def exported_name(n):
    """The Mach-O name of a node of clang's JSON AST if it declares an exported
    function or variable (not implicit, static, inline or defined in the header;
    a variable only if extern), else None."""
    k = n.get("kind")
    if k not in ("FunctionDecl", "VarDecl") or n.get("isImplicit"):
        return None
    if n.get("storageClass") == "static" or n.get("inline"):
        return None
    if k == "VarDecl" and n.get("storageClass") != "extern":
        return None
    if any(i.get("kind") == "CompoundStmt" for i in n.get("inner", [])):
        return None
    m = n.get("mangledName")
    if not m:
        return None
    return m[1:] if m.startswith("\x01") else m
