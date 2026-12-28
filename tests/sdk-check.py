#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""sdk-check.py SDK_DIR [options]  (use tests/sdk-check.sh)

Checks an SDK that make-open-sdk.sh made (macOS or another platform, make-open-sdk.sh --platform), without
running anything of it:
  files     the files that every SDK has, valid JSON, no broken or absolute links
  tbd       every .tbd is well formed (install name, versions, every architecture of the SDK)
            and, if data/libraries.txt names the library, has its install name
            (usr/lib/NAME.tbd, System/Library/Frameworks/NAME.framework/Versions/V/NAME.tbd)
  headers   every header of usr/include on its own with clang, for C and C++
            and every architecture; a header that fails and is not in
            tests/data/header-allow.txt (for the other platforms also
            tests/data/header-allow-embedded.txt) is an error (the headers in the list
            do not compile alone: they need another header first)
Options: --clang PATH (default clang), --gcc "COMMAND" (also check with this GCC for
x86_64, C and C++; the command may have options, for example -B...), --update-allow
(add the headers that fail and are in no allow list to the list of the
SDK's release, tests/data/header-allow-<release>.txt, if there is one (the other platforms:
header-allow-embedded.txt), else to
tests/data/header-allow.txt), --jobs N, --no-headers.
"""
import json
import os
import re
import shlex
import struct
import subprocess
import sys

ARCHS = ["x86_64", "arm64"]  # main() takes them from the SDK (SDKSettings.json)
SCAN_TARGET = "14.0"         # the target of the header compiles: that of the symbol scans (main() sets it)
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALLOW = os.path.join(ROOT, "tests", "data", "header-allow.txt")
# headers that fail only in one release (tests/data/header-allow-<release>.txt, each entry justified there)
ALLOW_RELEASE = os.path.join(ROOT, "tests", "data", "header-allow-%s.txt")
SKIP = re.compile(r"(^c\+\+/|_private\.h$|/private/|^sys/_pthread/|^i386/|^machine/)")
# the key of SupportedTargets in SDKSettings.json: the name of the SDK directory and the platform of the .tbd targets
# and of the clang triples (helpers/clang_scan.py)
PLATFORMS = {"macosx": ("MacOSX", "macos"), "iphoneos": ("iPhoneOS", "ios"),
             "iphonesimulator": ("iPhoneSimulator", "ios-simulator"), "appletvos": ("AppleTVOS", "tvos"),
             "appletvsimulator": ("AppleTVSimulator", "tvos-simulator"), "watchos": ("WatchOS", "watchos"),
             "watchsimulator": ("WatchSimulator", "watchos-simulator"), "xros": ("XROS", "xros"),
             "xrsimulator": ("XRSimulator", "xros-simulator")}
PLATFORM = "macosx"           # main() takes it from the SDK (SDKSettings.json)
VERSION = re.compile(r"^\d+(\.\d+){0,4}$")


class Report:
    def __init__(self):
        self.errors = 0

    def error(self, msg):
        self.errors += 1
        print("FAIL: " + msg)

    def info(self, msg):
        print(msg)


def check_versions(sdk, rep):
    """The version in the name of the SDK directory (MacOSX<V>.sdk, iPhoneOS<V>.sdk, ...) is the one of the files
    that name it."""
    name_of = PLATFORMS[PLATFORM][0]
    m = re.fullmatch(name_of + r"(\d+(?:\.\d+)+)\.sdk", os.path.basename(os.path.realpath(sdk)))
    if not m:
        rep.error("the directory name is not %s<version>.sdk" % name_of)
        return
    want = m.group(1)
    found = {}

    def read(rel):
        with open(os.path.join(sdk, rel)) as f:
            return f.read()

    def plist_string(rel, key):
        r = re.search(r"<key>%s</key>\s*<string>([^<]*)</string>" % key, read(rel))
        return r.group(1) if r else None
    checks = [
            ("SDKSettings.json Version", lambda: json.loads(read("SDKSettings.json"))["Version"]),
            ("SDKSettings.json CanonicalName",
             lambda: json.loads(read("SDKSettings.json"))["CanonicalName"].replace(PLATFORM, "", 1)),
            ("SDKSettings.plist Version", lambda: plist_string("SDKSettings.plist", "Version")),
            ("SystemVersion.plist ProductVersion",
             lambda: plist_string("System/Library/CoreServices/SystemVersion.plist", "ProductVersion")),
    ]
    if PLATFORM == "macosx":
        # (the SDKs of the other platforms name the macOS release of the sources there)
        checks.append(("OpenSDK.json macos.version", lambda: json.loads(read("OpenSDK.json"))["macos"]["version"]))
    for name, get in checks:
        try:
            found[name] = get()
        except (OSError, ValueError, KeyError, TypeError) as e:
            rep.error("version of the SDK: %s: %s" % (name, e))
    for name, v in found.items():
        if v != want:
            rep.error("the directory is %s%s.sdk, but %s is %s" % (name_of, want, name, v))


# object in usr/lib, the first deployment target that does NOT need it: the rule of the driver of Clang
# (clang/lib/Driver/ToolChains/Darwin.cpp, addStartObjectFileArgs): crt1.o below 10.5, crt1.10.5.o below 10.6,
# crt1.10.6.o below 10.8, dylib1.o below 10.5, dylib1.10.5.o and bundle1.o below 10.6, gcrt1.o (-pg) below 10.9
STARTUP_OBJECTS = [("crt1.o", (10, 5)), ("dylib1.o", (10, 5)), ("crt1.10.5.o", (10, 6)), ("dylib1.10.5.o", (10, 6)),
                   ("bundle1.o", (10, 6)), ("crt1.10.6.o", (10, 8)), ("gcrt1.o", (10, 9))]
# releases whose Csu has no build rule for an object (the Makefile of Csu-88; crt.c still describes gcrt1.o)
NOT_IN_CSU = {"10.15": ("gcrt1.o",)}
CPUS = {7: "i386", 0x01000007: "x86_64"}
# (xnu osfmk/mach/machine.h: CPU_TYPE_ARM and CPU_SUBTYPE_ARM_V6, V7, V7S, V7K)
CPU_ARM = 12
ARM_SUBTYPES = {6: "armv6", 9: "armv7", 11: "armv7s", 12: "armv7k"}
MH_OBJECT = 1


def thin_object(data, off, size):
    """(architecture, None) of the Mach-O object that DATA has at OFF (SIZE bytes), or (None, the reason)"""
    if size < 32 or off + size > len(data):
        return None, "the object is cut off"
    if data[off:off + 4] == b"\xce\xfa\xed\xfe":
        hdr = 28
    elif data[off:off + 4] == b"\xcf\xfa\xed\xfe":
        hdr = 32
    else:
        return None, "no Mach-O header"
    cpu, sub, ftype, ncmds, cmdsize = struct.unpack("<IIIII", data[off + 4:off + 24])
    if ftype != MH_OBJECT:
        return None, "not a relocatable object (file type %d)" % ftype
    if ncmds == 0 or cmdsize == 0 or hdr + cmdsize >= size:
        return None, "no load commands or no contents (%d commands, %d bytes)" % (ncmds, cmdsize)
    # the first command must be a segment (LC_SEGMENT or LC_SEGMENT_64) whose file range lies inside the object
    cmd, csize = struct.unpack("<II", data[off + hdr:off + hdr + 8])
    if cmd not in (1, 0x19) or csize > cmdsize:
        return None, "the first load command is no segment"
    fo, fs = struct.unpack("<QQ", data[off + hdr + 40:off + hdr + 56]) if cmd == 0x19 else \
        struct.unpack("<II", data[off + hdr + 32:off + hdr + 40])
    if fo + fs > size:
        return None, "the segment lies beyond the end of the file"
    if cpu == CPU_ARM and sub in ARM_SUBTYPES:
        return ARM_SUBTYPES[sub], None
    if cpu not in CPUS:
        return None, "unknown cpu type %#x" % cpu
    return CPUS[cpu], None


def object_archs(path):
    """(sorted architectures, None) of a valid Mach-O object or fat file of i386, x86_64 or 32-bit ARM,
    or (None, the reason)"""
    with open(path, "rb") as f:
        data = f.read()
    if data[:4] == b"\xca\xfe\xba\xbe":
        n = struct.unpack(">I", data[4:8])[0]
        if n == 0 or n > 8 or 8 + 20 * n > len(data):
            return None, "bad fat header"
        archs = []
        for i in range(n):
            cpu, sub, off, size, _ = struct.unpack(">IIIII", data[8 + 20 * i:28 + 20 * i])
            arch, why = thin_object(data, off, size)
            if why:
                return None, "slice %d: %s" % (i, why)
            if arch != (ARM_SUBTYPES.get(sub) if cpu == CPU_ARM else CPUS.get(cpu)):
                return None, "slice %d: the fat header says another architecture" % i
            archs.append(arch)
        return sorted(archs), None
    arch, why = thin_object(data, 0, len(data))
    return ([arch] if arch else None), why


def check_startup_objects(sdk, rep):
    """An SDK for a deployment target below 10.9 has the startup objects of Csu that Clang can ask for at the SDK's
    lowest target (STARTUP_OBJECTS, without those of NOT_IN_CSU), each a valid Mach-O object of the SDK's i386 /
    x86_64 architectures, and the license of Csu"""
    try:
        with open(os.path.join(sdk, "SDKSettings.json")) as f:
            settings = json.load(f)
        t = settings["SupportedTargets"]["macosx"]
        low = tuple(int(x) for x in t["MinimumDeploymentTarget"].split(".")[:2])
        archs = sorted(a for a in t["Archs"] if a in ("i386", "x86_64"))
    except (OSError, ValueError, KeyError) as e:
        rep.error("startup objects: %s" % e)
        return
    absent = NOT_IN_CSU.get(settings.get("Version"), ())
    want = [name for name, first in STARTUP_OBJECTS if low < first and name not in absent]
    if want:
        rep.info("startup objects: %s" % " ".join(want))
    for name in want:
        p = os.path.join(sdk, "usr", "lib", name)
        if not os.path.isfile(p):
            rep.error("missing startup object usr/lib/" + name)
            continue
        have, why = object_archs(p)
        if why:
            rep.error("usr/lib/%s is no valid Mach-O object: %s" % (name, why))
        elif have != archs:
            rep.error("usr/lib/%s has the architectures %s, not %s" % (name, have, archs))
    if want:
        lic = os.path.join(sdk, "usr", "share", "licenses", "open-sdk", "Csu")
        if not os.path.isdir(lic) or not os.listdir(lic):
            rep.error("no license of Csu (usr/share/licenses/open-sdk/Csu is missing or empty), "
                      "which the startup objects come from")
    for name, _ in STARTUP_OBJECTS:
        if name not in want and os.path.lexists(os.path.join(sdk, "usr", "lib", name)):
            rep.error("usr/lib/%s is there, but the lowest target %d.%d needs no such object or Csu has none"
                      % ((name,) + low))


def check_ios_startup_object(sdk, rep):
    """An iPhoneOS SDK for a lowest target below iOS 6 has crt1.3.1.o of Csu for its 32-bit architectures"""
    try:
        with open(os.path.join(sdk, "SDKSettings.json")) as f:
            t = json.load(f)["SupportedTargets"]["iphoneos"]
        low = int(t["MinimumDeploymentTarget"].split(".")[0])
        archs = sorted(a for a in t["Archs"] if a in ("armv6", "armv7", "armv7s"))
    except (OSError, ValueError, KeyError) as e:
        rep.error("startup objects: %s" % e)
        return
    if low >= 6 or not archs:
        return
    rep.info("startup objects: crt1.3.1.o")
    p = os.path.join(sdk, "usr", "lib", "crt1.3.1.o")
    if not os.path.isfile(p):
        rep.error("missing startup object usr/lib/crt1.3.1.o")
        return
    have, why = object_archs(p)
    if why:
        rep.error("usr/lib/crt1.3.1.o is no valid Mach-O object: %s" % why)
    elif have != archs:
        rep.error("usr/lib/crt1.3.1.o has the architectures %s, not %s" % (have, archs))
    lic = os.path.join(sdk, "usr", "share", "licenses", "open-sdk", "Csu")
    if not os.path.isdir(lic) or not os.listdir(lic):
        rep.error("no license of Csu (usr/share/licenses/open-sdk/Csu is missing or empty)")


def check_files(sdk, rep, core):
    cxx = ("usr/include/c++/v1/vector", "usr/lib/libc++.1.tbd")
    if os.path.basename(os.path.realpath(sdk)) == "iPhoneOS4.2.sdk":
        cxx = ("usr/include/c++/4.2.1/vector", "usr/lib/libstdc++.6.0.9.tbd")
        for rel in ("usr/include/c++/v1", "usr/include/cxxabi.h", "usr/include/__cxxabi_config.h", "usr/lib/libc++.1.tbd",
                    "usr/lib/libc++.tbd", "usr/lib/libc++abi.tbd"):
            if os.path.lexists(os.path.join(sdk, rel)):
                rep.error("iOS 4.2 had no libc++: " + rel)
    for rel in ("OpenSDK.json", "SDKSettings.json", "SDKSettings.plist", "README.LICENSE.txt",
                "System/Library/CoreServices/SystemVersion.plist", "usr/include/stdio.h", "usr/include/mach/mach.h",
                "usr/include/TargetConditionals.h", "usr/lib/libSystem.B.tbd",
                *cxx, "usr/lib/libresolv.9.tbd", "usr/share/licenses/open-sdk/LICENSES.md",
                "usr/share/licenses/open-sdk/own-files-0BSD/LICENSE.txt"):
        if not os.path.isfile(os.path.join(sdk, rel)):
            rep.error("missing file " + rel)
    try:
        with open(os.path.join(sdk, "OpenSDK.json")) as f:
            d = json.load(f)
        if d.get("name") != "osxcross-open-sdk" or d.get("format") != 1:
            rep.error("OpenSDK.json: name or format")
        if d.get("variant") not in ("full", "core"):
            rep.error("OpenSDK.json: variant")
        elif core is not None and (d["variant"] == "core") != core:
            rep.error("OpenSDK.json: variant %s does not match the files" % d["variant"])
        for p in d.get("projects", []):
            if "commit" in p and not re.fullmatch(r"[0-9a-f]{40}", p["commit"]):
                rep.error("OpenSDK.json: commit of " + p["name"])
        if not d.get("projects"):
            rep.error("OpenSDK.json: no projects")
    except (OSError, ValueError) as e:
        rep.error("OpenSDK.json: %s" % e)
    try:
        with open(os.path.join(sdk, "SDKSettings.json")) as f:
            s = json.load(f)
        for k in ("CanonicalName", "Version", "DefaultDeploymentTarget", "MaximumDeploymentTarget", "SupportedTargets"):
            if k not in s:
                rep.error("SDKSettings.json: no " + k)
        if "DefaultDeploymentTarget" in s and s["DefaultDeploymentTarget"] != s.get("Version"):
            rep.error("SDKSettings.json: DefaultDeploymentTarget is %s, not the Version %s"
                      % (s["DefaultDeploymentTarget"], s.get("Version")))
        if "MinimumDeploymentTarget" not in s.get("SupportedTargets", {}).get(PLATFORM, {}):
            rep.error("SDKSettings.json: no MinimumDeploymentTarget for " + PLATFORM)
    except (OSError, ValueError) as e:
        rep.error("SDKSettings.json: %s" % e)
    # the commit of the generator: the same value in the three files
    try:
        with open(os.path.join(sdk, "OpenSDK.json")) as f:
            c_open = json.load(f)["generator"]["commit"]
        with open(os.path.join(sdk, "SDKSettings.json")) as f:
            c_json = json.load(f).get("OpenSDKGeneratorCommit")
        with open(os.path.join(sdk, "SDKSettings.plist")) as f:
            m = re.search(r"<key>OpenSDKGeneratorCommit</key>\s*<string>([^<]*)</string>", f.read())
        c_plist = m.group(1) if m else None
        if not re.fullmatch(r"[0-9a-f]{40}(-modified)?|unknown", str(c_open)):
            rep.error("OpenSDK.json: generator commit '%s'" % c_open)
        if not (c_open == c_json == c_plist):
            rep.error("generator commit differs: OpenSDK.json %s, SDKSettings.json %s, SDKSettings.plist %s"
                      % (c_open, c_json, c_plist))
    except (OSError, ValueError, KeyError) as e:
        rep.error("generator commit: %s" % e)
    check_versions(sdk, rep)
    if PLATFORM == "macosx":
        check_startup_objects(sdk, rep)
    else:
        if PLATFORM == "iphoneos":
            check_ios_startup_object(sdk, rep)
        for rel in ("usr/lib/libobjc.A.tbd", "usr/lib/libobjc.tbd"):
            if not os.path.exists(os.path.join(sdk, rel)):
                rep.error("missing file " + rel)
    real = os.path.realpath(sdk)
    n = 0
    for d, dirs, files in os.walk(sdk):
        for name in dirs + files:
            p = os.path.join(d, name)
            if os.path.islink(p):
                n += 1
                t = os.readlink(p)
                if os.path.isabs(t):
                    rep.error("absolute link %s -> %s" % (os.path.relpath(p, sdk), t))
                elif not os.path.exists(p):
                    rep.error("broken link %s -> %s" % (os.path.relpath(p, sdk), t))
                elif not os.path.realpath(p).startswith(real + os.sep):
                    rep.error("link out of the SDK " + os.path.relpath(p, sdk))
    rep.info("files: %d links checked" % n)


def libraries():
    """{name: install name} of data/libraries.txt"""
    sys.path.insert(0, os.path.join(ROOT, "helpers"))
    from data_files import read_libraries
    return {k: v[0] for k, v in read_libraries(os.path.join(ROOT, "data", "libraries.txt")).items()}


def library_name(rel):
    """The name of data/libraries.txt of a .tbd of the SDK: usr/lib/NAME.tbd or
    System/Library/Frameworks/NAME.framework/Versions/V/NAME.tbd (None for the others)"""
    m = re.match(r"^usr/lib/([^/]+)\.tbd$", rel) or \
        re.match(r"^System/Library/Frameworks/([^/]+)\.framework/Versions/[^/]+/\1\.tbd$", rel)
    return m.group(1) if m else None


def check_tbd(sdk, rep):
    table = libraries()
    n = 0
    for d, _, files in os.walk(sdk):
        for name in files:
            if not name.endswith(".tbd"):
                continue
            p = os.path.join(d, name)
            if os.path.islink(p):
                continue
            n += 1
            rel = os.path.relpath(p, sdk)
            with open(p) as f:
                t = f.read()
            if not t.startswith("--- !tapi-tbd\n"):
                rep.error(rel + ": not a tbd")
                continue
            m = re.search(r"^install-name:\s+'?([^'\n]+)'?$", t, re.M)
            c = re.search(r"^current-version:\s+(\S+)$", t, re.M)
            k = re.search(r"^compatibility-version:\s+(\S+)$", t, re.M)
            if not (m and c and k):
                rep.error(rel + ": install name or versions missing")
                continue
            if not (VERSION.match(c.group(1)) and VERSION.match(k.group(1))):
                rep.error("%s: bad version %s %s" % (rel, c.group(1), k.group(1)))
            if any("%s-%s" % (a, PLATFORMS[PLATFORM][1]) not in t for a in ARCHS):
                rep.error(rel + ": architectures")
            if not m.group(1).startswith("/"):
                rep.error(rel + ": install name is not absolute")
            lib = library_name(rel)
            if lib in table and m.group(1) != table[lib]:
                rep.error("%s: install name %s, data/libraries.txt has %s" % (rel, m.group(1), table[lib]))
            if rel.startswith("System/Library/Frameworks/"):
                # the linker finds a re-exported library at its install name plus ".tbd"
                if m.group(1) + ".tbd" != "/" + rel:
                    rep.error("%s: install name %s is not the path of the file" % (rel, m.group(1)))
                if lib is None:
                    rep.error(rel + ": a .tbd of a framework must be Name.framework/Versions/V/Name.tbd")
            fw = re.match(r"^(System/Library/Frameworks/([^/]+)\.framework)/Versions/([^/]+)/", rel)
            if fw:
                top, nm, ver = fw.groups()
                cur = os.path.join(sdk, top, "Versions", "Current")
                if not os.path.islink(cur) or os.readlink(cur) != ver:
                    rep.error("%s: Versions/Current is not a link to %s" % (top, ver))
                if os.path.realpath(os.path.join(sdk, top, nm + ".tbd")) != os.path.realpath(p):
                    rep.error("%s: %s.tbd is not a link to Versions/Current/%s.tbd" % (top, nm, nm))
            if not re.search(r"symbols:\s*\[", t) and "re-exports" not in t and "reexported-libraries" not in t:
                rep.error(rel + ": no symbols")
    rep.info("tbd: %d files checked" % n)


def headers(sdk):
    inc = os.path.join(sdk, "usr", "include")
    res = []
    for d, _, files in os.walk(inc):
        for name in files:
            if name.endswith(".h"):
                rel = os.path.relpath(os.path.join(d, name), inc)
                if not SKIP.search(rel):
                    res.append(rel)
    return sorted(res)


def compile_one(args):
    cmd, sdk, hdr = args
    r = subprocess.run(cmd + [hdr_src(hdr)], input="", stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
    return hdr, r.returncode


def hdr_src(h):
    return "-"


def read_allow(path):
    """the paths of an allow list (empty if the file does not exist); a "#" starts a comment"""
    if not os.path.exists(path):
        return set()
    with open(path) as f:
        return {l.split("#")[0].strip() for l in f if l.split("#")[0].strip()}


def update_allow(shared_file, rel_file, shared, new):
    """--update-allow: the headers NEW that fail and are in no allow list go to the list of the
    release (REL_FILE) if there is one, else to the shared list; the two lists stay apart"""
    if os.path.exists(rel_file):
        # (appended: the entries of a release list say how they were checked, and the new ones are not yet)
        with open(rel_file, "a") as f:
            for h in sorted(new):
                f.write("%-40s # not checked yet (written by --update-allow)\n" % h)
        return
    with open(shared_file, "w") as f:
        f.write("# Headers of usr/include that do not compile on their own with clang or GCC (C and C++):\n"
                "# they need another header first, are for the kernel, or depend on a macro.  Paths only.\n"
                "# Written by tests/sdk-check.sh --update-allow; the SDK is checked for new failures against it.\n")
        for h in sorted(shared | set(new)):
            f.write(h + "\n")


def triple(arch, version):
    """the clang target of ARCH and VERSION for the platform of the SDK"""
    os_name = PLATFORMS[PLATFORM][1]
    name, _, env = os_name.partition("-")
    return "%s-apple-%s%s%s" % (arch, "macosx" if name == "macos" else name, version, env and "-" + env)


def run_headers(sdk, clang, gcc, jobs, rep, update):
    hs = headers(sdk)
    sdkv = SCAN_TARGET
    jobs_list = []
    fails = {}

    def one(arg):
        h, lang, arch, cmd = arg
        r = subprocess.run(cmd + ["-fsyntax-only", "-x", lang, "-"], input="#include <%s>\n" % h,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
        return h, r.returncode

    work = []
    for h in hs:
        for arch in ARCHS:
            for lang, std in (("c", "-std=gnu11"), ("c++", "-std=gnu++17")):
                work.append((h, lang, arch, [clang, "-target", triple(arch, sdkv), "-isysroot", sdk, std,
                                             "-Wno-everything"]))
        if gcc:
            for lang, std in (("c", "-std=gnu11"), ("c++", "-std=gnu++17")):
                work.append((h, lang, "x86_64", gcc + ["-isysroot", sdk, std, "-w"]))
    with ThreadPoolExecutor(max_workers=jobs) as ex:
        for h, rc in ex.map(one, work):
            if rc != 0:
                fails[h] = True
    failed = sorted(fails)
    shared = read_allow(ALLOW)
    rel_file = ALLOW_RELEASE % RELEASE
    if PLATFORM != "macosx":
        rel_file = ALLOW_RELEASE % "embedded"
    allow = shared | read_allow(rel_file)
    if update:
        update_allow(ALLOW, rel_file, shared, [h for h in failed if h not in allow])
        rep.info("headers: allow list written (%s)" % os.path.basename(rel_file if os.path.exists(rel_file) else ALLOW))
        return
    new = [h for h in failed if h not in allow]
    stale = sorted(h for h in allow if h not in fails and h in set(hs))
    for h in new:
        rep.error("header %s does not compile on its own" % h)
    rep.info("headers: %d checked (clang C and C++, %s%s), %d fail, %d of them are in the allow list; %d allow entries now pass"
             % (len(hs), " and ".join(ARCHS), ", GCC x86_64" if gcc else "", len(failed), len(failed) - len(new), len(stale)))


RELEASE = ""


def set_release(sdk):
    """PLATFORM, ARCHS, SCAN_TARGET and RELEASE from SDKSettings.json of the SDK"""
    global PLATFORM, ARCHS, SCAN_TARGET, RELEASE
    with open(os.path.join(sdk, "SDKSettings.json")) as f:
        d = json.load(f)
    RELEASE = d["Version"]
    # (the architectures that Clang knows as targets; x86_64h and arm64e are variants)
    PLATFORM = next((p for p in d["SupportedTargets"] if p in PLATFORMS), "macosx")
    ARCHS = d["SupportedTargets"][PLATFORM]["Archs"]
    sys.path.insert(0, os.path.join(ROOT, "helpers"))
    import clang_scan
    if PLATFORM == "macosx":
        ARCHS = [a for a in ARCHS if a in ("i386", "x86_64", "arm64")]
    else:
        clang_scan.configure(PLATFORMS[PLATFORM][1])
    SCAN_TARGET = clang_scan.scan_target(RELEASE)


def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        sys.stdout.write(__doc__)
        return 2
    sdk = os.path.abspath(argv[1])
    clang = "clang"
    gcc = None
    jobs = os.cpu_count() or 4
    update = no_headers = False
    a = argv[2:]
    while a:
        if a[0] == "--clang":
            clang = a[1]; a = a[2:]
        elif a[0] == "--gcc":
            gcc = shlex.split(a[1]); a = a[2:]
        elif a[0] == "--jobs":
            jobs = int(a[1]); a = a[2:]
        elif a[0] == "--update-allow":
            update = True; a = a[1:]
        elif a[0] == "--no-headers":
            no_headers = True; a = a[1:]
        else:
            sys.stderr.write("sdk-check.py: unknown option %s\n" % a[0])
            return 2
    rep = Report()
    set_release(sdk)
    core = None
    if os.path.isdir(os.path.join(sdk, "System", "Library", "Frameworks", "CoreFoundation.framework")):
        core = False
    elif os.path.isfile(os.path.join(sdk, "OpenSDK.json")):
        core = True
    check_files(sdk, rep, core)
    check_tbd(sdk, rep)
    if not no_headers:
        run_headers(sdk, clang, gcc, jobs, rep, update)
    print("%d errors" % rep.errors)
    return 1 if rep.errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
