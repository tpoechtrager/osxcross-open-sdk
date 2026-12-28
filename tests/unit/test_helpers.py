# SPDX-License-Identifier: GPL-2.0-only
"""Tests of the Python helpers and of the data files.  Standard library only,
no network, no compiler: python3 -m unittest discover -s tests/unit"""
import contextlib
import importlib.util
import io
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HELPERS = os.path.join(ROOT, "helpers")
TOOLS = os.path.join(ROOT, "tools")
DATA = os.path.join(ROOT, "data")
sys.path.insert(0, HELPERS)
import data_files  # noqa: E402


def run(script, *args):
    """Run a helper the way the generator does (python3 -I); (rc, stdout, stderr).
    SCRIPT is below helpers/, or tools/NAME."""
    r = subprocess.run([sys.executable, "-I", os.path.join(ROOT if script.startswith("tools/") else HELPERS, script)] + list(args),
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
    return r.returncode, r.stdout, r.stderr


def read(path):
    with open(path) as f:
        return f.read()


def readb(path):
    with open(path, "rb") as f:
        return f.read()


def load(name, where=None):
    spec = importlib.util.spec_from_file_location(name, os.path.join(where or HELPERS, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def version_lt(a, b):
    """lib/common.sh version_lt"""
    return [int(x) for x in a.split(".")] < [int(x) for x in b.split(".")]


class Tmp(unittest.TestCase):
    def setUp(self):
        self._td = tempfile.TemporaryDirectory()
        self.tmp = self._td.name

    def tearDown(self):
        self._td.cleanup()

    def path(self, name):
        return os.path.join(self.tmp, name)

    def write(self, name, text):
        p = self.path(name)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w") as f:
            f.write(text)
        return p


class MkTbd(Tmp):
    def test_reexport_library(self):
        syms = self.write("s", "x86_64 _a\narm64 _a\n")
        out = self.path("o.tbd")
        rc, _, err = run("write_tbd.py", out, "/x/A", "1", syms, "--compat", "1",
                         "--reexport-library", "/x/B.framework/B", "--reexport-library", "/x/C", "--archs", "x86_64 arm64")
        self.assertEqual(rc, 0, err)
        t = read(out)
        self.assertIn("reexported-libraries:\n  - targets:         [ x86_64-macos, arm64-macos, arm64e-macos ]\n"
                      "    libraries:       [ '/x/B.framework/B', '/x/C' ]\nexports:", t)
        rc, _, err = run("write_tbd.py", out, "/x/A", "1", syms, "--archs", "x86_64 arm64")
        self.assertEqual(rc, 0, err)
        self.assertNotIn("reexported-libraries", read(out))

    def test_two_architectures(self):
        syms = self.write("s", "x86_64 _a\nx86_64 _b\narm64 _a\narm64 _c\n")
        out = self.path("o.tbd")
        rc, _, err = run("write_tbd.py", out, "/usr/lib/libx.1.dylib", "1.2", syms, "--compat", "1", "--archs", "x86_64 arm64")
        self.assertEqual(rc, 0, err)
        t = read(out)
        self.assertIn("install-name:    '/usr/lib/libx.1.dylib'", t)
        self.assertIn("current-version: 1.2", t)
        self.assertIn("compatibility-version: 1", t)
        self.assertIn("x86_64-macos", t)
        self.assertIn("arm64-macos", t)
        # a symbol of one architecture is not listed for the other
        self.assertRegex(t, r"_b")
        self.assertRegex(t, r"_c")

    def test_weak_symbols(self):
        syms = self.write("s", "x86_64 _a\nx86_64 _w\narm64 _a\narm64 _w\n")
        re = self.write("r", "x86_64 _r\nx86_64 _v\narm64 _r\narm64 _v\n")
        weak = self.write("w", "x86_64 _w\nx86_64 _v\narm64 _w\narm64 _v\n")
        out = self.path("o.tbd")
        args = [out, "/x/A", "1", syms, "--reexport-symbols", re, "--archs", "x86_64 arm64"]
        rc, _, err = run("write_tbd.py", *args, "--weak-symbols", weak)
        self.assertEqual(rc, 0, err)
        ex, reex = read(out).split("reexports:")
        for t, s, w in ((ex, "_a", "_w"), (reex, "_r", "_v")):
            self.assertRegex(t, r"\n    symbols: +\[ %s \]\n" % s)
            self.assertRegex(t, r"\n    weak-symbols: +\[ %s \]\n" % w)
        # a weak symbol that the library does not have
        rc, _, err = run("write_tbd.py", *args, "--weak-symbols", self.write("w", "arm64 _none\n"))
        self.assertNotEqual(rc, 0)
        self.assertIn("_none", err)

    def test_replaces_a_symlink(self):
        syms = self.write("s", "x86_64 _a\narm64 _a\n")
        target = self.write("target.tbd", "keep me\n")
        link = self.path("link.tbd")
        os.symlink(target, link)
        rc, _, err = run("write_tbd.py", link, "/usr/lib/libx.dylib", "1", syms, "--compat", "1", "--archs", "x86_64 arm64")
        self.assertEqual(rc, 0, err)
        self.assertEqual(read(target), "keep me\n")
        self.assertFalse(os.path.islink(link))

    def test_deterministic(self):
        syms = self.write("s", "arm64 _z\narm64 _a\nx86_64 _m\n")
        a, b = self.path("a.tbd"), self.path("b.tbd")
        run("write_tbd.py", a, "/usr/lib/libx.dylib", "1", syms, "--compat", "1", "--archs", "x86_64 arm64")
        run("write_tbd.py", b, "/usr/lib/libx.dylib", "1", syms, "--compat", "1", "--archs", "x86_64 arm64")
        self.assertEqual(read(a), read(b))

    def test_architectures_of_the_option(self):
        # --archs: only those architectures, the lines of others are ignored
        syms = self.write("s", "i386 _old\nx86_64 _a\narm64 _a\n")
        out = self.path("o.tbd")
        rc, _, err = run("write_tbd.py", out, "/usr/lib/libx.dylib", "1", syms, "--compat", "1", "--archs", "x86_64")
        self.assertEqual(rc, 0, err)
        t = read(out)
        self.assertIn("targets:         [ x86_64-macos ]", t)
        self.assertNotIn("_old", t)
        self.assertNotIn("arm64", t)


class Scrub(Tmp):
    def test_scrub_forms(self):
        m = load("scrub_platforms")
        cases = [
            ("void f(void) __API_UNAVAILABLE(bridgeos);", "void f(void) ;"),
            ("__API_AVAILABLE(macos(10.0), bridgeos(2.0))", "__API_AVAILABLE(macos(10.0))"),
            ("__API_AVAILABLE(bridgeos(2.0), macos(10.0))", "__API_AVAILABLE(macos(10.0))"),
            ("__API_UNAVAILABLE(macos, bridgeos)", "__API_UNAVAILABLE(macos)"),
            # the macros of the framework headers have no underscores
            ("OSStatus f(void) API_UNAVAILABLE(bridgeos);", "OSStatus f(void) ;"),
            ("API_AVAILABLE(macos(10.0), bridgeos(2.0))", "API_AVAILABLE(macos(10.0))"),
            ("API_UNAVAILABLE(macos, bridgeos)", "API_UNAVAILABLE(macos)"),
            ("API_UNAVAILABLE(bridgeos, macos)", "API_UNAVAILABLE(macos)"),
            ("MY_API_UNAVAILABLE(bridgeos)", "MY_API_UNAVAILABLE(bridgeos)"),
            # the platform argument of __OS_AVAILABILITY(_MSG) stays (objc/objc-api.h)
            ("__OS_AVAILABILITY(bridgeos,introduced=_vers)", "__OS_AVAILABILITY(bridgeos,introduced=_vers)"),
            ("__OS_AVAILABILITY_MSG(bridgeos,deprecated=_dep,_msg)", "__OS_AVAILABILITY_MSG(bridgeos,deprecated=_dep,_msg)"),
            ("nothing here", "nothing here"),
        ]
        for src, want in cases:
            got, _ = m.scrub(src, "bridgeos")
            self.assertEqual(got.strip(), want.strip(), src)

    def test_every_directory_and_the_notice(self):
        self.write("inc/a.h", "/* l */\nint a API_UNAVAILABLE(bridgeos);\n")
        self.write("fw/Security.framework/Headers/b.h", "/* l */\nint b API_UNAVAILABLE(bridgeos);\nint c __API_AVAILABLE(macos(10.0), bridgeos(2.0));\n")
        self.write("fw/Other.framework/Headers/c.h", "int d;\n")
        rc, out, err = run("scrub_platforms.py", "2026-11-26", self.path("inc"), self.path("fw/Security.framework/Headers"),
                           self.path("fw/Other.framework/Headers"))
        self.assertEqual(rc, 0, err)
        self.assertIn("3 substitutions in 2 files", out)
        b = read(self.path("fw/Security.framework/Headers/b.h"))
        self.assertNotRegex(read(self.path("inc/a.h")) + b, r"(?m)^[^/].*bridgeos")   # not in the lines of code
        self.assertIn("/* Modified by osxcross-open-sdk (2026-11-26): the platform bridgeos removed", b)
        self.assertEqual(read(self.path("fw/Other.framework/Headers/c.h")), "int d;\n")


class Notice(Tmp):
    def test_after_license_comment(self):
        p = self.write("a.h", "/* license */\n#ifndef A\n#define A\n#endif\n")
        run("notice.py", "2026-11-24", p, "something changed")
        t = read(p)
        self.assertTrue(t.startswith("/* license */\n/* Modified by osxcross-open-sdk (2026-11-24): something changed. */\n#ifndef A"))

    def test_without_comment_and_idempotent(self):
        p = self.write("b.h", "int x;\n")
        run("notice.py", "2026-11-24", p, "x")
        run("notice.py", "2026-11-24", p, "x")
        t = read(p)
        self.assertEqual(t.count("Modified by osxcross-open-sdk"), 1)
        self.assertTrue(t.endswith("int x;\n"))

    def test_second_text_is_added_behind_the_first(self):
        p = self.write("c.h", "/* license */\n#define A 1\n")
        run("notice.py", "2026-11-24", p, "first")
        run("notice.py", "2026-11-24", p, "second")
        run("notice.py", "2026-11-24", p, "second")
        t = read(p)
        self.assertEqual(t.count("Modified by osxcross-open-sdk"), 2)
        self.assertLess(t.index("first"), t.index("second"))
        self.assertTrue(t.endswith("#define A 1\n"))


class TreeHash(Tmp):
    def make(self, root):
        self.write(os.path.join(root, "a/f.h"), "one\n")
        os.symlink("f.h", os.path.join(self.path(root), "a/l.h"))

    def test_same_tree_same_hash_any_time(self):
        self.make("t1")
        self.make("t2")
        os.utime(self.path("t2/a/f.h"), (1, 1))
        h1 = run("tree_hash.py", self.path("t1"))[1]
        h2 = run("tree_hash.py", self.path("t2"))[1]
        self.assertEqual(h1, h2)
        self.assertRegex(h1.strip(), r"^[0-9a-f]{64}$")

    def test_content_mode_and_link_change_the_hash(self):
        self.make("t1")
        base = run("tree_hash.py", self.path("t1"))[1]
        self.write("t1/a/f.h", "two\n")
        self.assertNotEqual(run("tree_hash.py", self.path("t1"))[1], base)
        self.write("t1/a/f.h", "one\n")
        self.assertEqual(run("tree_hash.py", self.path("t1"))[1], base)
        os.chmod(self.path("t1/a/f.h"), 0o755)
        self.assertNotEqual(run("tree_hash.py", self.path("t1"))[1], base)
        os.chmod(self.path("t1/a/f.h"), 0o644)
        os.unlink(self.path("t1/a/l.h"))
        os.symlink("other.h", self.path("t1/a/l.h"))
        self.assertNotEqual(run("tree_hash.py", self.path("t1"))[1], base)


class CutSyms(Tmp):
    def test_names_newer_than_the_version(self):
        syms = self.write("s", "armv7 _a\narmv7 _new\narmv7 _new$NOCANCEL\narmv7 ___new\narmv7 ___new_nocancel\n"
                               "armv7 _opt\narmv7 _old\narmv7 ___other\n")
        newer = self.write("n", "_new\n")
        intro = self.write("i", "# comment\n_opt 13.0  # later\n_old 10.0\n")
        rc, out, err = run("cut_syms.py", syms, "--version", "10.3", "--newer", newer, "--introduced", intro)
        self.assertEqual(rc, 0, err)
        self.assertIn("5 of 8", out)
        self.assertEqual(read(syms), "armv7 _a\narmv7 _old\narmv7 ___other\n")


class PlatformTargets(Tmp):
    def test_scan_target_of_an_older_platform_version(self):
        m = load("clang_scan")
        m.configure("ios")
        self.assertEqual(m.scan_target("10.3"), "10.3")
        self.assertEqual(m.scan_target("26.5"), m.PLATFORMS["ios"][3])
        m.configure("macos")
        self.assertEqual(m.scan_target("10.13"), "10.13")

    def test_tbd_targets_of_32_bit_arm(self):
        for os_name, arch in (("ios", "armv6"), ("ios", "armv7"), ("ios", "armv7s"), ("watchos", "armv7k")):
            syms = self.write("s", arch + " _a\n")
            out = self.path("o.tbd")
            rc, _, err = run("write_tbd.py", out, "/usr/lib/libx.dylib", "1", syms, "--compat", "1", "--os", os_name,
                             "--archs", arch)
            self.assertEqual(rc, 0, err)
            self.assertIn("targets:         [ %s-%s ]" % (arch, os_name), read(out))

    def test_personality_of_sjlj_architectures(self):
        m = load("cxx_syms")
        for name, text in (("cxxabiv1", ""), ("fundamental-types", ""), ("itanium-base", "_base\n"), ("std-misc", ""),
                           ("new-delete", ""), ("std-exceptions", ""), ("itanium-exceptions", ""),
                           ("personality-v0", "___gxx_personality_v0\n"), ("personality-sjlj", "___gxx_personality_sj0\n")):
            self.write("llvm/libcxxabi/lib/%s.exp" % name, text)
        fake = type(sys)("cxx_derived_syms")
        fake.derive = lambda *a: {"_derived"}
        old = sys.modules.get("cxx_derived_syms")
        sys.modules["cxx_derived_syms"] = fake
        try:
            for arch, want in (("armv6", "___gxx_personality_sj0"), ("armv7", "___gxx_personality_sj0"), ("armv7s", "___gxx_personality_sj0"),
                               ("armv7k", "___gxx_personality_v0")):
                with contextlib.redirect_stdout(io.StringIO()):
                    m.main(["cxx_syms.py", self.path("llvm"), self.tmp, "--archs", arch, "--target-version", "10.3"])
                names = [l.split()[1] for l in read(self.path("libcxxabi.syms")).splitlines()]
                self.assertEqual(sorted(names), sorted(["_base", want]), arch)
        finally:
            if old is None:
                del sys.modules["cxx_derived_syms"]
            else:
                sys.modules["cxx_derived_syms"] = old


class AvailDsl(Tmp):
    DSL = "version macos 13.3\nversion ios 16.4\nversion macos 14.0\nversion ios 17.0\nversion macos 15.0\nversion ios 18.0\n"

    def test_ios_version(self):
        p = self.write("a.dsl", self.DSL)
        self.assertEqual(run("avail_dsl.py", "--ios-version", p, "14.0")[1].strip(), "17.0")

    def test_cut_after_the_release(self):
        base = self.write("base.dsl", "# base\nversion macos 13.3\nversion ios 16.4\n")
        extra = self.write("extra.dsl", "version macos 14.0\nversion ios 17.0\nversion macos 15.0\nversion ios 18.0\n")
        out = self.path("out.dsl")
        rc, _, err = run("avail_dsl.py", base, extra, "14.0", out)
        self.assertEqual(rc, 0, err)
        t = read(out)
        self.assertIn("version macos 14.0", t)
        self.assertNotIn("version macos 15.0", t)

    def test_maccatalyst_variant_name(self):
        # the DSL of AvailabilityVersions-138.7 names the variant iosmac (GCC does not know that name),
        # the later tags macCatalyst; both end up as macCatalyst with the alias iosmac
        old = "variant\t\tios\t\t\t\t\tiosmac\t\tMACCATALYST\tavailability_aliases=macCatalyst\nversion macos 14.0\n"
        new = "variant     ios                 macCatalyst   MACCATALYST\nversion macos 14.0\n"
        for name, text in (("old", old), ("new", new)):
            base = self.write(name + ".dsl", text)
            extra = self.write(name + "-extra.dsl", "")
            out = self.path(name + "-out.dsl")
            rc, _, err = run("avail_dsl.py", base, extra, "14.0", out)
            self.assertEqual(rc, 0, err)
            lines = [l.split() for l in read(out).splitlines() if l.startswith("variant")]
            self.assertEqual(lines, [["variant", "ios", "macCatalyst", "MACCATALYST", "availability_aliases=iosmac"]])


class CxxSite(Tmp):
    def test_template(self):
        src = self.write("in", "#cmakedefine01 _LIBCPP_HAS_THREADS\n#cmakedefine _LIBCPP_ABI_VERSION @LIBCXX_ABI_VERSION@\n"
                               "#cmakedefine01 _LIBCPP_UNKNOWN_OPTION\n#cmakedefine _LIBCPP_PSTL_BACKEND_LIBDISPATCH\n")
        out = self.path("out")
        rc, _, err = run("write_cxx_config_site.py", src, out)
        self.assertEqual(rc, 0, err)
        t = read(out)
        self.assertIn("#define _LIBCPP_HAS_THREADS 1", t)
        self.assertIn("#define _LIBCPP_UNKNOWN_OPTION 0", t)
        self.assertIn("#define _LIBCPP_ABI_VERSION 1", t)
        self.assertIn("#define _LIBCPP_PSTL_BACKEND_LIBDISPATCH", t)


class OpenSdkJson(Tmp):
    OWN = ["--own-files", os.path.join(DATA, "own-files.txt"), "--own-headers", os.path.join(DATA, "headers")]

    def test_content_has_no_date_or_host(self):
        projects = self.write("p.tsv", "xnu\txnu-1\t" + "a" * 40 + "\nLibc\tLibc-1\t" + "b" * 40 + "\n")
        out = self.path("OpenSDK.json")
        args = ["generator_commit=unknown", "macos_version=26.5", "macos_release=macos-265",
                "variant=full", "libcxx=21.1.8", "sqlite_url=https://example.org/s.zip", "sqlite_sha256=" + "c" * 64]
        rc, _, err = run("write_open_sdk_json.py", out, projects, *(self.OWN + args))
        self.assertEqual(rc, 0, err)
        d = json.loads(read(out))
        self.assertEqual(d["name"], "osxcross-open-sdk")
        self.assertEqual([p["name"] for p in d["projects"]], ["Libc", "sqlite", "xnu"])
        self.assertEqual(d["variant"], "full")
        self.assertIn("usr/lib/*.tbd", d["own_files"])
        text = read(out)
        self.assertNotRegex(text, r"20\d\d-\d\d-\d\d")
        out2 = self.path("2.json")
        run("write_open_sdk_json.py", out2, projects, *(self.OWN + args))
        self.assertEqual(text, read(out2))

    def test_core_has_no_sqlite_and_fewer_own_files(self):
        projects = self.write("p.tsv", "xnu\txnu-1\t" + "a" * 40 + "\n")
        out = self.path("c.json")
        run("write_open_sdk_json.py", out, projects, *self.OWN, "generator_commit=0123456789abcdef0123456789abcdef01234567-modified", "macos_version=26.5",
            "macos_release=macos-265", "variant=core", "libcxx=21.1.8")
        d = json.loads(read(out))
        self.assertEqual([p["name"] for p in d["projects"]], ["xnu"])
        self.assertNotIn("usr/include/xpc/xpc.h", d["own_files"])

    def test_fallback_only_if_the_sdk_has_the_own_file(self):
        projects = self.write("p.tsv", "xnu\txnu-1\t" + "a" * 40 + "\n")
        args = ["generator_commit=unknown", "macos_version=14.3", "macos_release=macos-143", "variant=full", "libcxx=16.0.6"]
        der = "usr/include/libDER/DERItem.h"
        self.write("sdk/" + der, read(os.path.join(DATA, "headers", der)))
        run("write_open_sdk_json.py", self.path("sdk/OpenSDK.json"), projects, *(self.OWN + args))
        self.assertIn(der, json.loads(read(self.path("sdk/OpenSDK.json")))["own_files"])
        self.write("sdk/" + der, "/* the file of xnu */\n")
        run("write_open_sdk_json.py", self.path("sdk/OpenSDK.json"), projects, *(self.OWN + args))
        self.assertNotIn(der, json.loads(read(self.path("sdk/OpenSDK.json")))["own_files"])


class Manifest(Tmp):
    def test_read_and_new_offline(self):
        m = load("manifest", TOOLS)
        base = self.write("base.txt", "# c\nxnu xnu-1 " + "a" * 40 + "\nLibm Libm-1 " + "b" * 40 + "\nAvailabilityVersions AvailabilityVersions-100 " + "c" * 40 + "\nsqlite u " + "d" * 64 + "\nxz g v1 " + "f" * 40 + "\n")
        self.assertEqual([r[0] for r in m.read_projects(base)], ["xnu", "Libm", "AvailabilityVersions"])
        rel = self.write("rel.json", json.dumps({"projects": [{"project": "xnu", "tag": "xnu-2"},
                                                         {"project": "AvailabilityVersions", "tag": "AvailabilityVersions-134"}]}))
        m.ls_remote = lambda url, ref: "e" * 40
        out = self.path("out.txt")
        with contextlib.redirect_stdout(io.StringIO()):
            m.cmd_new("26.6", base, rel, out)
        lines = [l.split() for l in read(out).splitlines() if l.strip() and not l.startswith("#")]
        d = {l[0]: l for l in lines}
        self.assertEqual(d["xnu"][1:], ["xnu-2", "e" * 40, "release"])
        self.assertEqual(d["Libm"][1:], ["Libm-1", "e" * 40, "fixed"])
        # AvailabilityVersions before tag 135 keeps the old tag
        self.assertEqual(d["AvailabilityVersions"][1], "AvailabilityVersions-100")
        self.assertIn("sqlite", d)
        self.assertEqual(d["xz"][1:], list(m.read_manifest_xz(base)))

    def test_header_of_the_manifests(self):
        # the head of every manifest of 10.9 to 13.3 is the one that the tool writes (its base, pages, ...)
        m = load("manifest", TOOLS)
        self.assertEqual(m.header_lines("13.3", "macos-133", None, [], "x/macos-143.txt", [], True)[3],
                         "# the tag of the base manifest macos-143.txt; earlier: release.json of the earlier releases -.")
        for f in sorted(os.listdir(os.path.join(DATA, "manifests"))):
            text = read(os.path.join(DATA, "manifests", f))
            self.assertNotIn("last published", text, f)
            if "devtools:" in text:
                self.assertRegex(text, r"the tag of the base manifest macos-1[14]3\.txt;", f)

    def test_new_from_a_list_of_tags(self):
        # a base of "<project> <tag>" lines has no sqlite line: the newest manifest gives it
        m = load("manifest", TOOLS)
        base = self.write("base.txt", "xnu xnu-1\nLibm Libm-1\n")
        rel = self.write("rel.json", json.dumps({"projects": [{"project": "xnu", "tag": "xnu-2"}]}))
        m.ls_remote = lambda url, ref: "e" * 40
        out = self.path("out.txt")
        with contextlib.redirect_stdout(io.StringIO()):
            m.cmd_new("26.6", base, rel, out)
        d = {l.split()[0]: l.split() for l in read(out).splitlines() if l.strip() and not l.startswith("#")}
        self.assertEqual(d["xnu"][1], "xnu-2")
        self.assertEqual(d["sqlite"][1:], list(m.read_manifest(m.newest_manifest())[1]))
        self.assertEqual(d["xz"][1:], list(m.read_manifest_xz(m.newest_manifest())))


class CsuObjects(Tmp):
    def test_the_objects_a_minimum_needs(self):
        m = load("write_csu_objects")
        # the rules of addStartObjectFileArgs in clang/lib/Driver/ToolChains/Darwin.cpp
        self.assertEqual(m.needed("10.9"), [])
        self.assertEqual(m.needed("11.0"), [])
        self.assertEqual(m.needed("10.8"), ["gcrt1.o"])
        self.assertEqual(m.needed("10.7"), ["crt1.10.6.o", "gcrt1.o"])
        self.assertEqual(m.needed("10.6"), ["crt1.10.6.o", "gcrt1.o"])
        self.assertEqual(m.needed("10.5"), ["crt1.10.5.o", "dylib1.10.5.o", "bundle1.o", "crt1.10.6.o", "gcrt1.o"])
        self.assertEqual(sorted(m.needed("10.4")), sorted(n for n, _ in m.NEEDS))
        self.assertEqual({n for n, _ in m.NEEDS + m.NEEDS_IOS}, set(m.RECIPES))

    def test_the_objects_of_ios(self):
        m = load("write_csu_objects")
        self.assertEqual(m.needed("5.0", ios=True), ["crt1.3.1.o"])
        self.assertEqual(m.needed("6.0", ios=True), [])
        self.assertIn("crt1.3.1.o", m.RECIPES)

    def test_needed_status(self):
        for target, rc in (("10.6", 0), ("10.8", 0), ("10.9", 1), ("11.0", 1)):
            self.assertEqual(run("write_csu_objects.py", "--min-target", target, "--needed")[0], rc, target)

    def thin(self, name, cputype):
        import struct
        p = self.path(name)
        with open(p, "wb") as f:
            f.write(struct.pack("<IIIIIIII", 0xFEEDFACE, cputype, 3, 1, 0, 0, 0, 0) + b"x" * 40)
        return p

    def test_fat_file(self):
        import struct
        m = load("write_csu_objects")
        out = self.path("fat.o")
        m.fat([self.thin("a", 0x01000007), self.thin("b", 7)], out)
        data = readb(out)
        magic, n = struct.unpack(">II", data[:8])
        self.assertEqual((magic, n), (0xCAFEBABE, 2))
        archs = [struct.unpack(">IIIII", data[8 + 20 * i:28 + 20 * i]) for i in range(n)]
        self.assertEqual([a[0] for a in archs], [7, 0x01000007])   # i386 first, as lipo sorts them
        for cputype, _, off, size, align in archs:
            self.assertEqual((off % 4096, align), (0, 12))
            self.assertEqual(struct.unpack("<II", data[off:off + 8])[1], cputype)
        m.fat([self.thin("c", 7)], out)
        self.assertEqual(readb(out), readb(self.path("c")))

    def test_remove_the_objects_a_higher_minimum_does_not_need(self):
        m = load("write_csu_objects")
        lib = self.path("lib")
        os.makedirs(lib)
        for n, _ in m.NEEDS:
            self.write("lib/" + n, "x")
        self.write("lib/libSystem.B.tbd", "x")
        self.assertEqual(m.remove_unneeded(lib, "10.9"), [n for n, _ in m.NEEDS])
        self.assertEqual(os.listdir(lib), ["libSystem.B.tbd"])
        for n, _ in m.NEEDS:
            self.write("lib/" + n, "x")
        rc, out, _ = run("write_csu_objects.py", "--remove", lib, "--min-target", "10.8")
        self.assertEqual(rc, 0)
        self.assertEqual(sorted(os.listdir(lib)), ["gcrt1.o", "libSystem.B.tbd"])

    def test_licenses_list_csu_only_with_its_objects(self):
        m = load("write_licenses")
        sdk = self.path("sdk")
        os.makedirs(os.path.join(sdk, "usr", "lib"))
        self.assertFalse(m.startup_objects(sdk))
        self.assertFalse(m.startup_objects(None))
        self.write("sdk/usr/lib/crt1.10.6.o", "x")
        self.assertTrue(m.startup_objects(sdk))


class MakeLicenses(Tmp):
    def src_tree(self, with_sqlite):
        """A source directory with a license file for every project of the list"""
        m = load("write_licenses")
        src = self.path("src")
        for ent in m.P:
            if ent[1] is None:
                continue
            d = os.path.join(src, ent[1])
            os.makedirs(d, exist_ok=True)
            if ent[0] != "libdispatch":   # libdispatch: no license file, the Apache text is added
                self.write(os.path.join("src", ent[1], "LICENSE"), ent[0] + " license\n")
            top = ent[1].split("/")[0]
            self.write(os.path.join("src", top, ".open-sdk-tag"), "%s-1.0\n" % top)
        self.write("src/xnu/APPLE_LICENSE", "APSL\n")
        self.write("src/CF/.open-sdk-tag", "CF-1153.18\n")
        if with_sqlite:
            self.write("src/sqlite-amalgamation-3430200/sqlite3.h", '/* blessing */\n#define SQLITE_VERSION        "3.43.2"\n')
        return src

    def run_it(self, variant, with_sqlite, extra=()):
        src = self.src_tree(with_sqlite)
        out = self.path("out")
        args = [src, out, variant, os.path.join(DATA, "licenses", "0BSD.txt"),
                "--apache-license", os.path.join(DATA, "licenses", "Apache-2.0.txt"),
                "--scl-license", os.path.join(DATA, "licenses", "swift-corelibs-foundation-LICENSE.txt"),
                "--own-files", os.path.join(DATA, "own-files.txt"), "--own-headers", os.path.join(DATA, "headers"),
                "--sdk", self.path("sdk"), "--projects-out", self.path("projects.tsv")]
        if with_sqlite:
            args += ["--sqlite", os.path.join(src, "sqlite-amalgamation-3430200")]
        args += list(extra)
        rc, _, err = run("write_licenses.py", *args)
        self.assertEqual(rc, 0, err)
        return out, read(os.path.join(out, "LICENSES.md"))

    def test_only_the_projects_of_the_manifest(self):
        # the sources of libstdcxx and keymgr of another release are in src, but not in this release's manifest
        _, md = self.run_it("core", False, ["--manifest-projects", "xnu Libc"])
        self.assertIn("| xnu | xnu-1.0 |", md)
        self.assertNotIn("libstdcxx", md)
        self.assertNotIn("keymgr", md)
        _, md = self.run_it("core", False, ["--manifest-projects", "xnu Libc libstdcxx keymgr"])
        self.assertIn("libstdcxx", md)
        self.assertIn("keymgr", md)

    def test_llvm_only_with_libcxx(self):
        # iOS 4.2 has libstdc++ instead of libc++
        _, md = self.run_it("core", False)
        self.assertNotIn("| LLVM ", md)
        os.makedirs(self.path("sdk/usr/include/c++/v1"))
        _, md = self.run_it("core", False)
        self.assertIn("| LLVM libc++ |", md)
        self.assertIn("| LLVM libc++abi |", md)

    def test_core(self):
        os.makedirs(self.path("sdk/usr/include/c++/v1"))
        out, md = self.run_it("core", False)
        self.assertTrue(md.startswith("# Licenses of the open SDK (core SDK)\n"))
        self.assertIn("| xnu | xnu-1.0 |", md)
        self.assertNotIn("| zlib |", md)
        self.assertNotIn("sqlite", md)
        self.assertEqual(read(os.path.join(out, "README.txt")), md)
        self.assertEqual(read(os.path.join(out, "own-files-0BSD", "LICENSE.txt")), read(os.path.join(DATA, "licenses", "0BSD.txt")))
        self.assertTrue(os.path.isfile(os.path.join(out, "libdispatch", "LICENSE-Apache-2.0.txt")))
        rows = [l.split("\t") for l in read(self.path("projects.tsv")).splitlines()]
        self.assertIn(["llvm-project", "llvm-project-1.0", "?"], rows)
        self.assertEqual(len(rows), len({r[0] for r in rows}))

    def own_section(self, md):
        """The paths in the list of the files written for this SDK, and the list items"""
        sec = md.split("## Files written for this SDK\n", 1)[1]
        items = [l for l in sec.splitlines() if l.startswith("- ")]
        return [re.match(r"- `([^`]+)`", l).group(1) for l in items], items

    def expected_own(self, variant):
        return sorted(p for p, var, how, _ in data_files.read_own_files(os.path.join(DATA, "own-files.txt"))
                      if (var == "all" or var == variant) and how != "fallback")

    def test_own_files_are_those_of_the_variant(self):
        for variant in ("core", "full"):
            _, md = self.run_it(variant, variant != "core")
            paths, _ = self.own_section(md)
            self.assertEqual(sorted(paths), self.expected_own(variant), variant)
        _, core = self.run_it("core", False)
        for p in ("xpc/xpc.h", "libDER/DERItem.h", "CoreFoundation.framework/Versions/A/Modules/module.modulemap"):
            self.assertNotIn(p, core)

    def test_own_files_have_their_notes_and_the_fallback_its_condition(self):
        der = "usr/include/libDER/DERItem.h"
        _, md = self.run_it("full", True)
        self.assertNotIn(der, md)       # the SDK has no copy of ours: the file is xnu's
        self.write("sdk/" + der, read(os.path.join(DATA, "headers", der)))
        _, md = self.run_it("full", True)
        # (an SDK that has headers but no os/log.h, as those before macOS 10.12, does not list it)
        self.assertNotIn("usr/include/os/log.h", md)
        self.write("sdk/usr/include/os/log.h", "")
        _, md = self.run_it("full", True)
        paths, items = self.own_section(md)
        self.assertIn(der, paths)
        self.assertIn("`%s`: only where xnu has no EXTERNAL_HEADERS/libDER" % der, md)
        self.assertIn("- `usr/include/os/log.h`: stand-ins that trace nothing", items)
        self.assertIn("- `OpenSDK.json`", items)

    def test_full_names_the_versions_of_sqlite_and_cf(self):
        _, md = self.run_it("full", True)
        self.assertIn("| sqlite | 3.43.2 (sqlite-amalgamation-3430200) |", md)
        self.assertIn("(upstream amalgamation 3.43.2)", md)
        self.assertIn("CoreFoundation.framework/Headers (CF-1153.18)", md)
        self.assertIn("| swift-corelibs-foundation | swift-6.4.3-RELEASE | Apache 2.0 with Runtime Library Exception |", md)
        self.assertIn("Runtime Library Exception", read(self.path("out/swift-corelibs-foundation/LICENSE.txt")))
        _, md = self.run_it("core", False)
        self.assertNotIn("swift-corelibs-foundation", md)


class SecurityHeaders(Tmp):
    def test_follows_the_includes(self):
        self.write("sec/header_symlinks/Security/Security.h", "#include <Security/A.h>\n")
        self.write("sec/header_symlinks/Security/A.h", "#include <Security/B.h>\n#include <Security/Missing.h>\n")
        self.write("sec/header_symlinks/Security/B.h", "generic\n")
        self.write("sec/header_symlinks/macOS/Security/B.h", "macOS\n")
        self.write("sec/header_symlinks/Security/Unused.h", "\n")
        os.makedirs(self.path("dest"))
        rc, _, err = run("security_headers.py", self.path("sec"), self.path("dest"))
        self.assertEqual(rc, 0, err)
        self.assertEqual(sorted(os.listdir(self.path("dest"))), ["A.h", "B.h", "Security.h"])
        self.assertEqual(read(self.path("dest/B.h")), "macOS\n")

    def test_public_headers_of_the_xcode_project(self):
        # a tag without header_symlinks: the Public headers of the target Security_osx
        self.write("sec/header_symlinks/README.txt", "\n")
        self.write("sec/base/Security.h", "#include <Security/A.h>\n#include <Security/P.h>\n#include <Security/I.h>\n")
        self.write("sec/lib/A.h", "\n")
        self.write("sec/lib/P.h", "\n")
        self.write("sec/lib/I.h", "\n")
        self.write("sec/Security.xcodeproj/project.pbxproj", """// !$*UTF8*$!
{
\tobjects = {
\t\tR /* root */ = {isa = PBXGroup; children = (G1, G2, ); sourceTree = "<group>"; };
\t\tG1 = {isa = PBXGroup; children = (F1, ); path = base; sourceTree = "<group>"; };
\t\tG2 = {isa = PBXGroup; children = (F2, F3, ); name = "lib files"; path = lib; sourceTree = "<group>"; };
\t\tF1 /* Security.h */ = {isa = PBXFileReference; path = Security.h; sourceTree = "<group>"; };
\t\tF2 = {isa = PBXFileReference; name = A.h; path = A.h; sourceTree = "<group>"; };
\t\tF3 = {isa = PBXFileReference; path = lib/P.h; sourceTree = SOURCE_ROOT; };
\t\tB1 = {isa = PBXBuildFile; fileRef = F1; settings = {ATTRIBUTES = (Public, ); }; };
\t\tB2 = {isa = PBXBuildFile; fileRef = F2; settings = {ATTRIBUTES = (Public, ); }; };
\t\tB3 = {isa = PBXBuildFile; fileRef = F3; settings = {ATTRIBUTES = (Private, ); }; };
\t\tH1 = {isa = PBXHeadersBuildPhase; files = (B1, B2, B3, ); };
\t\tT1 = {isa = PBXNativeTarget; buildPhases = (H1, ); name = Security_osx; };
\t\tT2 = {isa = PBXNativeTarget; buildPhases = (); name = Security_ios; };
\t};
}
""")
        os.makedirs(self.path("dest"))
        rc, _, err = run("security_headers.py", self.path("sec"), self.path("dest"))
        self.assertEqual(rc, 0, err)
        self.assertEqual(sorted(os.listdir(self.path("dest"))), ["A.h", "Security.h"])


class GenSymbols(Tmp):
    def test_evidence_and_aliases(self):
        m = load("libsystem_syms")
        self.assertTrue(m.has_evidence("_stat$INODE64", {"stat"}))
        self.assertTrue(m.has_evidence("__exit", {"_exit"}))
        self.assertFalse(m.has_evidence("_nothere", {"stat"}))
        for fn in m.ALIAS_FILES:
            self.write(os.path.join("src", fn), "# comment\n_a _b\n_c _d # x\nbad line here\n")
        self.assertEqual(m.alias_pairs(self.path("src")), [("_a", "_b"), ("_c", "_d")] * len(m.ALIAS_FILES))

    def test_a_public_header_is_no_evidence(self):
        m = load("libsystem_syms")
        self.write("src/Libc/include/sgtty.h", "int gtty(int);\n")
        self.write("src/Libc/include/private/sgtty_np.h", "int spi(int);\n")
        self.write("src/Libc/gen/x.c", "int real(void)\n{\n}\n")
        self.write("src/xnu/osfmk/mach/syscall_sw.h", "kernel_trap(trap,-1,1)\n")
        corpus, _ = m.corpus_of(self.path("src"), {"sgtty.h", "mach/syscall_sw.h"})
        self.assertEqual([m.has_evidence("_" + n, corpus) for n in ("gtty", "spi", "real", "trap")],
                         [False, True, True, True])

    def test_never_exported(self):
        m = load("libsystem_syms")
        self.write("src/libunwind/src/Unwind_AppleExtras.cpp", "  #define NEVER_HERE(sym)\nNEVER_HERE(__register_frame_info)\n"
                   "NOT_HERE_BEFORE_10_6(_Unwind_Resume)\n")
        hidden = {"___register_frame_info"}
        self.assertEqual(m.never_exported(self.path("src")), hidden)
        # x86 SDKs of macOS up to 12.3 have them
        for arch in ("i386", "x86_64"):
            for release in ("10.9", "10.15", "11.3", "12.3"):
                self.assertEqual(m.never_exported(self.path("src"), arch, release), set(), (arch, release))
            for release in ("13.3", "26.5"):
                self.assertEqual(m.never_exported(self.path("src"), arch, release), hidden, (arch, release))
        self.assertEqual(m.never_exported(self.path("src"), "arm64", "11.3"), hidden)
        m.clang_scan.configure("ios-simulator")
        self.addCleanup(m.clang_scan.configure, "macos")
        self.assertEqual(m.never_exported(self.path("src"), "x86_64", "12.3"), hidden)

    def kept(self, os_name, arch, syms, syscalls=()):
        m = load("libsystem_syms")
        m.clang_scan.configure(os_name)
        self.addCleanup(m.clang_scan.configure, "macos")
        self.write("src/xnu/libsyscall/Platforms/syscall.map", "_fsync ___fsync\n")
        self.write("src/xnu/libsyscall/Platforms/MacOSX/%s/syscall.map" % arch, "_stat ___stat64\n")
        self.write("src/xnu/libsyscall/custom/custom.s", "")
        self.write("src/Libm/Exports/libm_Intel.a.exp", "_sin\n_drem\n___fpclassifyd\n_cos$fenv_access_off\n")
        self.write("sdk/usr/include/architecture/arm/math.h", "/* drem */\n#define NAN __nan( )\nextern double sin(double);\n")
        return m.kept_symbols(arch, set(syms), set(), {"drem", "a"}, set(), self.path("src"), set(syscalls), set(),
                              sdk=self.path("sdk"))

    def test_the_target_of_a_syscall_alias_needs_a_stub(self):
        self.assertEqual(self.kept("macos", "arm64", ["_a"], ["___fsync"]), {"_a", "_fsync", "___fsync", "_stat"})

    def test_math_functions_of_the_x86_64_simulators(self):
        base = {"_fsync", "_stat"}
        self.assertEqual(self.kept("macos", "x86_64", ["_drem"]) - base, {"_sin", "_drem", "___fpclassifyd", "_cos$fenv_access_off"})
        self.assertEqual(self.kept("ios-simulator", "x86_64", ["_drem"]) - base, {"_sin"})

    def test_i386_custom_globals(self):
        # custom.s of xnu: each architecture takes the names of its own part
        m = load("libsystem_syms")
        self.write("src/xnu/libsyscall/custom/custom.s",
                   '#include "SYS.h"\n\n#if defined(__i386__)\n\t.globl _i386_get_ldt\n_i386_get_ldt:\n\t.globl _i386_set_ldt\n'
                   '\t.globl __thread_set_tsd_base\n#elif defined(__x86_64__)\n\t.globl _i386_other_x86_64\n'
                   '\t.globl __thread_set_tsd_base\n#elif defined(__arm64__)\n\t.globl _i386_other_arm\n#else\n#endif\n')
        self.assertEqual(m.i386_custom_globals(self.path("src"), "i386"), {"_i386_get_ldt", "_i386_set_ldt"})
        self.assertEqual(m.i386_custom_globals(self.path("src"), "x86_64"), {"_i386_other_x86_64"})

    def test_header_list(self):
        m = load("libsystem_syms")
        for h in ("stdio.h", "kern/x.h", "sys/ubc.h", "foo_private.h", "later.h"):
            self.write("sdk/usr/include/" + h, "\n")
        self.write("sdk/work/headers.list", "stdio.h\nkern/x.h\nsys/ubc.h\nfoo_private.h\n")
        self.assertEqual(m.header_list(self.path("sdk")), ["stdio.h"])


class SyscallSyms(Tmp):
    # as create-syscalls.pl writes a stub file for a call that a syscall.map line takes over on i386
    CLOSE = ('#define __SYSCALL_32BIT_ARG_BYTES 4\n#include "SYS.h"\n\n'
             '#if defined(__x86_64__) || defined(__arm64__)\n__SYSCALL2(_close, close, 1, cerror)\n'
             '#else\n__SYSCALL2(___close, close, 1, cerror)\n#endif\n\n')

    def test_the_name_of_the_else_branch(self):
        m = load("syscall_syms")
        self.assertEqual(m.renamed_stubs(self.CLOSE, ["i386", "x86_64", "arm64e", "armv7"]),
                         {"i386": {"___close"}, "x86_64": set(), "arm64e": set(), "armv7": {"___close"}})

    def test_no_name_without_an_else_branch(self):
        m = load("syscall_syms")
        text = '#include "SYS.h"\n\n#if defined(__i386__)\n__SYSCALL2(___stat64, stat64, 2, cerror)\n#endif\n'
        self.assertEqual(m.renamed_stubs(text, ["i386", "x86_64"]), {"i386": set(), "x86_64": set()})


class Parallel(Tmp):
    def test_results_in_the_order_of_the_items(self):
        m = load("parallel")
        # (the first item ends last)
        def work(i):
            time.sleep(0.2 if i == 0 else 0)
            return i * 10
        for workers in (1, 2, 8):
            self.assertEqual(m.fork_map(work, range(5), workers), [0, 10, 20, 30, 40])

    def test_the_first_failed_item_names_the_error(self):
        m = load("parallel")

        def work(i):
            if i:
                time.sleep(0.2 if i == 1 else 0)
                sys.exit("item %d failed" % i)
            return i
        with self.assertRaises(SystemExit) as e:
            m.fork_map(work, range(3), 3)
        self.assertEqual(e.exception.code, "item 1 failed")

    def test_cpus(self):
        m = load("parallel")
        old = os.environ.pop("OPEN_SDK_CPUS", None)
        try:
            self.assertGreaterEqual(m.cpus(), 1)
            os.environ["OPEN_SDK_CPUS"] = "3"
            self.assertEqual(m.cpus(), 3)
            os.environ["OPEN_SDK_CPUS"] = "0"
            self.assertRaises(SystemExit, m.cpus)
        finally:
            os.environ.pop("OPEN_SDK_CPUS", None)
            if old is not None:
                os.environ["OPEN_SDK_CPUS"] = old


class CxxSymbols(Tmp):
    def test_not_reexported_by_libcxx(self):
        for arch in ("x86_64", "arm64"):
            self.write("llvm/libcxx/lib/abi/%s-apple-darwin.libcxxabi.v1.stable.exceptions.nonew.abilist" % arch,
                       "{'is_defined': True, 'name': '__Zcxx'}\n{'is_defined': True, 'name': '__Zabi'}\n"
                       "{'is_defined': False, 'name': '__Zundef'}\n")
        for n in ("cxxabiv1", "fundamental-types", "itanium-base", "std-misc", "new-delete",
                  "std-exceptions", "itanium-exceptions", "personality-v0"):
            self.write("llvm/libcxxabi/lib/%s.exp" % n, "__Zabi\n" if n == "cxxabiv1" else "")
        self.write("llvm/libcxxabi/lib/symbols-not-reexported.exp", "# comment\n__Znre\n")
        os.makedirs(self.path("out"))
        rc, _, err = run("cxx_syms.py", self.path("llvm"), self.path("out"), "--archs", "x86_64 arm64")
        self.assertEqual(rc, 0, err)
        self.assertEqual(read(self.path("out/libcxx.syms")), "x86_64 __Zcxx\narm64 __Zcxx\n")
        self.assertEqual(read(self.path("out/libcxxabi.syms")), "x86_64 __Zabi\nx86_64 __Znre\narm64 __Zabi\narm64 __Znre\n")
        self.assertEqual(read(self.path("out/libcxxabi-reexported.syms")), "x86_64 __Zabi\narm64 __Zabi\n")


@unittest.skipUnless(shutil.which(os.environ.get("MAKE", "make")), "no make")
class XnuHeaders(Tmp):
    """helpers/xnu_headers.py with a made-up xnu tree and stubs of unifdef and decomment"""

    def install(self, unifdef="", decomment="", security=None):
        names = ["h%d.h" % i for i in range(303)]
        self.write("xnu/bsd/Makefile", "INSTALL_MI_LIST = %s\n" % " ".join(names))
        for n in names:
            self.write("xnu/bsd/" + n, "int x;\n")
        if security is not None:
            self.write("xnu/security/Makefile", security)
        # ($last: the header; the stub of decomment reads /dev/stdin)
        self.script("unifdef", 'for last; do :; done\n%s\ncat "$last"\n' % unifdef)
        self.script("decomment", 'in=$(cat)\n%s\nprintf "%%s\\n" "$in"\n' % decomment)
        return run("xnu_headers.py", self.path("xnu"), self.path("dest"), self.path("unifdef"), self.path("decomment"))

    def script(self, name, body):
        os.chmod(self.write(name, "#!/bin/sh\n" + body), 0o755)

    def test_unifdef_statuses(self):
        # (1: unifdef changed the file)
        rc, _, err = self.install(unifdef='case $last in */h7.h) echo "int y;"; exit 1;; esac')
        self.assertEqual(rc, 0, err)

    def test_killed_unifdef(self):
        rc, _, err = self.install(unifdef='case $last in */h7.h) echo "int"; kill -9 $$;; esac')
        self.assertEqual(rc, 1, err)
        self.assertIn("unifdef failed", err)

    def test_killed_decomment(self):
        self.write("mark", "")
        rc, _, err = self.install(unifdef='case $last in */h7.h) echo "int mark;"; exit 1;; esac',
                                  decomment='case $in in *mark*) kill -9 $$;; esac')
        self.assertEqual(rc, 1, err)
        self.assertIn("decomment failed", err)

    def test_failed_make(self):
        rc, out, err = self.install(security="$(error stub)\n")
        self.assertNotEqual(rc, 0, out)
        self.assertIn("make failed in security", err)


class CxxCompile(Tmp):
    """cxx_derived_syms.compile_all() with a stub of clang"""

    def compile(self, body, may_fail=True):
        clang = self.write("clang", "#!/bin/sh\n" + body + "\n")
        os.chmod(clang, 0o755)
        m = load("cxx_derived_syms")
        src = self.path("libcxx/src/a.cpp")
        return m.compile_all(clang, self.tmp, self.tmp, "t", self.tmp, [src], lambda f: may_fail)

    def test_compile_error(self):
        for text in ("1 error generated.", "20 errors generated.", "1 warning and 2 errors generated."):
            self.assertEqual(self.compile('echo "%s" >&2; exit 1' % text), {}, text)
        self.assertRaises(SystemExit, self.compile, 'echo "1 error generated." >&2; exit 1', False)

    def test_crash_or_kill(self):
        for body in ("kill -9 $$",
                     'echo "1 error generated." >&2; exit 254',
                     # (what Clang 16 prints for a crash of cc1, with status 1)
                     'echo "PLEASE ATTACH THE FOLLOWING FILES TO THE BUG REPORT:" >&2; exit 1',
                     "exit 70"):
            with self.assertRaises(SystemExit, msg=body):
                self.compile(body)


class SpiSymbols(Tmp):
    def test_declared_defined_missing(self):
        m = load("spi_syms")
        self.write("src/p/private/a.h", "extern int a_one;\nvoid a_two(void);\n")
        self.write("src/p/src/a.c", "int a_one;\nvoid a_two(void) {}\n")
        self.write("src/p/tests/t.c", "int a_test(void);\n")
        self.write("src/p/private/b.h", "int a_test(void);\n")
        e = [("_a_one", "p", "private/a.h"), ("_a_two", "p", "private/a.h"), ("_a_new", "p", "private/a.h")]
        self.assertEqual(m.spi_symbols(self.path("src"), e), (["_a_one", "_a_two"], ["_a_new"], []))
        # declared, but only a test names it
        _, _, err = m.spi_symbols(self.path("src"), [("_a_test", "p", "private/b.h")])
        self.assertEqual(len(err), 1)
        # a header that the release does not have: left out, like a name that the header lacks
        syms, missing, err = m.spi_symbols(self.path("src"), [("_x", "p", "no.h")])
        self.assertEqual((syms, missing, err), ([], ["_x"], []))
        lst = self.write("l.txt", "# c\n_a_one p private/a.h 10.9 # x\n_a_new p private/a.h 11.3\n")
        opts = ["--archs", "x86_64 arm64", "--macos", "10.10"]
        rc, out, err = run("spi_syms.py", self.path("src"), lst, self.path("out"), *opts)
        self.assertEqual(rc, 0, err)
        self.assertIn("_a_new", out)
        self.assertEqual(read(self.path("out")), "x86_64 _a_one\narm64 _a_one\n")
        self.write("bad.txt", "_a_one p private/a.h\n")
        self.assertNotEqual(run("spi_syms.py", self.path("src"), self.path("bad.txt"), self.path("out"), *opts)[0], 0)
        # the first release does not fit the header: too late, too early
        for first, rel in (("10.11", "10.10"), ("10.9", "11.3")):
            lst = self.write("l.txt", "_a_one p private/a.h %s\n_a_new p private/a.h %s\n" % (first, first))
            rc, _, err = run("spi_syms.py", self.path("src"), lst, self.path("out"), "--archs", "x86_64", "--macos", rel)
            self.assertNotEqual(rc, 0)
            self.assertIn("from macOS %s on" % first, err)

    def test_list_of_the_repository(self):
        releases = [r[0] for r in data_files.read_releases(os.path.join(DATA, "releases.txt"))]
        for sym, proj, hdr, first in data_files.lines(os.path.join(DATA, "symbols", "libsystem-spi.txt")):
            self.assertTrue(sym.startswith("_"))
            self.assertTrue(hdr.endswith(".h"))
            self.assertIn(first, releases)


class SwiftStubs(Tmp):
    def fake_llvm(self, nm_fails_for):
        """a directory with llvm-otool and llvm-nm that answer like the real ones for a one-symbol dylib"""
        d = self.path("llvm")
        os.makedirs(d)
        for name, body in (("llvm-otool", 'echo "$3:"; echo /usr/lib/swift/libswiftX.dylib'),
                           ("llvm-nm", 'case "$*" in *--arch=%s*) echo "nm: no such arch" >&2; exit 1;; esac\n'
                                       'echo "0000 T _swift_x"' % nm_fails_for)):
            self.write("llvm/" + name, "#!/bin/sh\n" + body + "\n")
            os.chmod(os.path.join(d, name), 0o755)
        self.write("dylibs/libswiftX.dylib", "x")
        return d

    def test_no_stub_with_an_empty_architecture(self):
        d = self.fake_llvm("i386")
        args = [self.path("dylibs"), self.path("out"), d, os.path.join(HELPERS, "write_tbd.py")]
        rc, out, err = run("swift_stubs.py", *args, "--archs", "x86_64 i386")
        self.assertNotEqual(rc, 0)
        self.assertIn("i386", err)
        self.assertFalse(os.path.exists(self.path("out/libswiftX.tbd")))
        # every architecture has symbols: the stub is made
        rc, out, err = run("swift_stubs.py", *args, "--archs", "x86_64")
        self.assertEqual(rc, 0, err)
        self.assertTrue(os.path.exists(self.path("out/libswiftX.tbd")))


class CheckLibraries(Tmp):
    def test_differences(self):
        m = load("check_libraries", TOOLS)
        os.makedirs(self.path("src"))
        rc, out, _ = run("tools/check_libraries.py", self.path("src"))
        self.assertEqual(rc, 1)
        self.assertIn("libz.1: missing file zlib/zlib.xcconfig", out)
        self.write("src/zlib/zlib.xcconfig", "INSTALL_PATH = /usr/lib\nPRODUCT_NAME = z.$(DYLIB_COMPATIBILITY_VERSION)\n"
                   "DYLIB_CURRENT_VERSION = 1.2.12\nDYLIB_COMPATIBILITY_VERSION = 1\n")
        rc, out, _ = run("tools/check_libraries.py", self.path("src"))
        self.assertNotIn("libz.1:", out)
        # every library of the table has a check
        names = set(data_files.read_libraries(os.path.join(DATA, "libraries.txt")))
        self.assertTrue(set(m.CHECKS) <= names)

    def test_every_value_is_compared(self):
        """a wrong install name or version of the tables is a difference, not silently accepted"""
        m = load("check_libraries", TOOLS)
        self.write("src/zlib/zlib.xcconfig", "INSTALL_PATH = /usr/lib\nDYLIB_COMPATIBILITY_VERSION = 1\n"
                   "DYLIB_CURRENT_VERSION = 1.2.11\nPRODUCT_NAME = z.$(DYLIB_COMPATIBILITY_VERSION)\n")
        self.write("src/libiconv/libiconv.xcodeproj/project.pbxproj",
                   "DYLIB_COMPATIBILITY_VERSION = 7;\nDYLIB_CURRENT_VERSION = 7;\nINSTALL_PATH = /usr/lib;\n"
                   "PRODUCT_NAME = iconv.2;\n")
        good = m.library_values

        def values(install=None, compat=None):
            def f(data, name, release):
                i, c, p = good(data, name, release)
                return (install if name == "libz.1" and install else i, c,
                        compat if name == "libiconv.2" and compat else p)
            return f
        for fn, bad in ((values(), None), (values(install="/wrong/libz.1.dylib"), "libz.1:"),
                        (values(compat="99"), "libiconv.2:")):
            m.library_values = fn
            notes = []
            res = m.check(self.path("src"), "10.14", notes)
            if bad:
                self.assertTrue([r for r in res if r.startswith(bad)], (bad, res))
            else:
                self.assertFalse([r for r in res if r.startswith(("libz.1:", "libiconv.2:"))], res)
                # everything of these two libraries is compared
                self.assertFalse([n for n in notes if n.startswith(("libz.1:", "libiconv.2:"))], notes)
        # a value that no pattern compares is reported
        m.library_values = good
        notes = []
        m.check(self.path("src"), "10.14", notes)
        self.assertIn("libSystem.B: compatibility version 1", notes)
        self.assertIn("libpanel.5.4: no check (install name, current and compatibility version)", notes)

    def test_values_of_a_release(self):
        m = load("check_libraries", TOOLS)
        self.assertEqual(m.tag_number("58286.270.3.0.1"), "58286")
        self.assertEqual(m.tag_number("1356.100.2.0.1"), "1356.100.2")
        # the versions of data/library-versions.txt for the release, tag: from its manifest
        self.write("src/zlib/zlib.xcconfig", "INSTALL_PATH = /usr/lib\nPRODUCT_NAME = z.$(DYLIB_COMPATIBILITY_VERSION)\n"
                   "DYLIB_CURRENT_VERSION = 1.2.11\nDYLIB_COMPATIBILITY_VERSION = 1\n")
        self.write("src/libffi/libffi.xcodeproj/project.pbxproj", "PRODUCT_NAME = ffi;\nINSTALL_PATH = /usr/lib;\n")
        res = m.check(self.path("src"), "10.14")
        self.assertFalse([r for r in res if r.startswith(("libz.1:", "libffi:"))], res)
        res = m.check(self.path("src"), "26.5")
        self.assertTrue([r for r in res if r.startswith("libz.1:")])
        # a release with only the core SDK: only the libraries of the core SDK
        res = m.check(self.path("src"), "10.13")
        self.assertFalse([r for r in res if r.split(":")[0] not in m.CORE], res)
        # libstdc++ only where the manifest has libstdcxx
        self.assertTrue([r for r in res if r.startswith("libstdc++.6.0.9:")], res)
        self.assertFalse([r for r in m.check(self.path("src"), "10.14") if r.startswith("libstdc++.6.0.9:")])
        self.assertEqual(m.check(self.path("src"), "9.9"), ["unknown release 9.9 (data/releases.txt)"])


class DocSymbols(Tmp):
    def page(self, path, eid, mods, mac="10.0", kind="func", ext=None, objc=False, decl=None, refs=(), other=None):
        """decl: the platforms of the declaration, and no metadata.platforms (or other: these); refs: pages that
        it names"""
        m = {"externalID": eid, "modules": [{"name": x} for x in mods], "symbolKind": kind,
             "platforms": [{"name": "iOS", "introducedAt": "2.0"}] + ([{"name": "macOS", "introducedAt": mac}] if mac else [])}
        if ext:
            m["extendedModule"] = ext
        page = {"metadata": m, "abstract": [{"text": "not copied"}],
                "identifier": {"interfaceLanguage": "occ" if objc else "swift"}}
        if decl is not None:
            m["platforms"] = other
            if other is None:
                del m["platforms"]
            page["primaryContentSections"] = [{"kind": "content", "content": []},
                                              {"kind": "declarations", "declarations": [{"platforms": decl}]}]
        page["references"] = {"doc://x/" + r: {"kind": "symbol", "url": "/documentation/" + r,
                                               "title": "not copied"} for r in refs}
        self.write("docs/data/" + path + ".json", json.dumps(page))
        with open(self.path("docs/index.tsv"), "a") as f:
            f.write("https://developer.apple.com/tutorials/data/documentation/%s.json\t200\t2026-11-2%dT01:00:00Z\n"
                    % (path, len(path) % 2 + 6))

    def test_static_declarations(self):
        static = load("doc_symbols", TOOLS).skip_static

        def section(text, lang="occ", platform="macOS"):
            return {"kind": "declarations", "declarations": [
                {"languages": [lang], "platforms": [platform], "tokens": [{"text": text}]}]}

        local = section("static const int Key;")
        public = section("extern const int Key;")
        self.assertTrue(static({"primaryContentSections": [local]}))
        self.assertFalse(static({"primaryContentSections": [local, public]}))
        self.assertFalse(static({"primaryContentSections": [section("static int Key;", platform="iOS")]}))
        self.assertFalse(static({"primaryContentSections": [section("static var key", lang="swift")]}))
        self.assertFalse(static({}))
        page = {"primaryContentSections": [section("func next()", "swift")],
                "variantOverrides": [{"patch": [{"op": "replace", "path": "/primaryContentSections/0",
                                                 "value": section("static inline int Next(void);")}]}]}
        self.assertTrue(static(page))
        page["metadata"] = {"externalID": "c:@F@Next", "platforms": [{"name": "macOS", "renamed": "NewNext"}]}
        self.assertFalse(static(page))
        page["metadata"]["platforms"][0]["name"] = "iOS"
        self.assertTrue(static(page))
        # The preferred Objective-C page must not fall back to a Swift page with the same ID.
        self.page("coregraphics/next()", "c:@F@Next", ["Core Graphics"])
        self.page("coregraphics/next", "c:@F@Next", ["Core Graphics"], objc=True)
        path = "docs/data/coregraphics/next.json"
        doc = json.loads(read(self.path(path)))
        doc["primaryContentSections"] = [section("static int Next(void);")]
        self.write(path, json.dumps(doc))
        self.page("coregraphics/keep", "c:@F@Keep", ["Core Graphics"])
        rc, out, err = run("tools/doc_symbols.py", "--docs", self.path("docs/data"),
                           "--out", self.path("out"), "CoreGraphics")
        self.assertEqual(rc, 0, out + err)
        result = read(self.path("out/CoreGraphics.txt"))
        self.assertIn("_Keep ", result)
        self.assertNotIn("_Next ", result)

    def test_lists(self):
        self.page("coregraphics/cgfoo(_:)", "c:@F@CGFoo", ["Core Graphics"])
        self.page("coregraphics/kcgbar", "c:@kCGBar", ["Core Graphics"], "26.0", "var")
        self.page("coregraphics/cgonlyios", "c:@F@CGOnlyIOS", ["Core Graphics"], None)
        self.page("coregraphics/cgcontext/init(data:)", "c:@F@_CGInit", ["Core Graphics"])
        self.page("coregraphics/cgmacro", "c:@macro@CG_MACRO", ["Core Graphics"])
        self.page("coregraphics/cgenum", "c:@E@CGE@kCGE1", ["Core Graphics"], kind="case")
        self.page("coregraphics/cgalias", "c:@CGAlias", ["Core Graphics"], kind="typealias")
        self.page("foundation/nskey/new", "c:@NSKeyNew", ["Foundation"], kind="property", ext="Foundation")
        self.page("foundation/nskey/font", "c:@NSFontName", ["Foundation"], kind="property", ext="Foundation")
        self.page("foundation/nsnotification/name/pdfx", "c:@PDFXNotification", ["Foundation"], kind="property",
                  ext="Foundation")
        self.page("foundation/nslog", "c:@F@NSLog", ["Foundation"])
        self.page("appkit/nsappkitversionnumber", "c:@NSAppKitVersionNumber", ["AppKit"], kind="var")
        self.page("appkit/nsbase", "c:@NSBaseKey", ["AppKit"], kind="var")
        # under Foundation in Swift, the Objective-C pages name the frameworks
        self.page("foundation/nskey/lang", "c:@NSLangAttribute", ["Foundation"], kind="property", ext="Foundation")
        self.page("appkit/nslangattribute", "c:@NSLangAttribute", ["AppKit"], "10.13", "var", objc=True)
        self.page("foundation/nsnotification/name/pdfy", "c:@PDFYNotification", ["Foundation"], kind="property",
                  ext="Foundation")
        self.page("pdfkit/pdfynotification", "c:@PDFYNotification", ["PDFKit"], kind="var", objc=True)
        self.write("base/Headers/Foundation/NSKey.h", "GS_EXPORT NSString *const NSKeyNew;\n"
                   "GS_EXPORT NSString *const PDFYNotification;\n"
                   "GS_EXPORT NSString *const NSBaseKey;\nGS_EXPORT_CLASS @interface X\n")
        self.write("gui/Headers/AppKit/NSAttr.h", "/* APPKIT_EXPORT int NSNot; */\nAPPKIT_EXPORT NSString *NSFontName;\n"
                   "APPKIT_EXPORT void NSBeep(void);\n")
        rc, out, err = run("tools/doc_symbols.py", "--docs", self.path("docs/data"), "--out", self.path("out"),
                           "CoreGraphics", "Foundation", "AppKit")
        self.assertEqual(rc, 2, out + err)  # Foundation and AppKit need GNUstep
        rc, out, err = run("tools/doc_symbols.py", "--docs", self.path("docs/data"), "--out", self.path("out"),
                           "--gnustep-base", self.path("base"), "--gnustep-gui", self.path("gui"),
                           "CoreGraphics", "Foundation", "AppKit")
        self.assertEqual(rc, 0, out + err)
        rows = {}
        for fw in ("CoreGraphics", "Foundation", "AppKit"):
            t = read(self.path("out/%s.txt" % fw))
            self.assertNotIn("not copied", t)
            rows[fw] = [l.split() for l in t.splitlines() if l and not l.startswith("#")]
        self.assertEqual(rows["CoreGraphics"], [["_CGFoo", "func", "10.0", "coregraphics/cgfoo(_:)"],
                                                ["_kCGBar", "data", "26.0", "coregraphics/kcgbar"]])
        self.assertIn("fetched 2026-11-26 to 2026-11-27", read(self.path("out/CoreGraphics.txt")))
        # NSFontName: under Foundation, but gnustep-gui declares it; PDFXNotification: a member of an
        # extension that neither declares; NSBaseKey: under AppKit, stays there
        self.assertEqual([r[0] for r in rows["Foundation"]], ["_NSKeyNew", "_NSLog"])
        self.assertEqual(rows["AppKit"], [["_NSAppKitVersionNumber", "data", "10.0", "appkit/nsappkitversionnumber"],
                                          ["_NSBaseKey", "data", "10.0", "appkit/nsbase"],
                                          ["_NSFontName", "data", "10.0", "foundation/nskey/font", "gnustep-gui"],
                                          ["_NSLangAttribute", "data", "10.13", "appkit/nslangattribute"]])

    def test_a_page_without_platforms_has_those_of_its_declarations(self):
        self.page("coregraphics/cgstream", "c:@F@CGStream", ["Core Graphics"], decl=["Mac Catalyst", "macOS"])
        self.page("coregraphics/kcgstream", "c:@kCGStream", ["Core Graphics"], kind="var", decl=["macOS"])
        self.page("coregraphics/cgcatalyst", "c:@F@CGCatalyst", ["Core Graphics"], decl=["iOS", "Mac Catalyst"])
        # metadata.platforms of other platforms: their releases count from 26.0 on
        self.page("audiotoolbox/atnew", "c:@F@ATNew", ["Audio Toolbox"], decl=["iOS", "macOS"],
                  other=[{"name": "visionOS", "introducedAt": "26.1"}, {"name": "iOS", "introducedAt": "26.0"}])
        self.page("audiotoolbox/atold", "c:@F@ATOld", ["Audio Toolbox"], decl=["iOS", "macOS"],
                  other=[{"name": "iOS", "introducedAt": "17.0"}])
        self.page("audiotoolbox/atios", "c:@F@ATiOS", ["Audio Toolbox"], decl=["iOS"],
                  other=[{"name": "iOS", "introducedAt": "26.0"}])
        self.page("coregraphics/cgnodecl", "c:@F@CGNoDecl", ["Core Graphics"], decl=[])
        rc, out, err = run("tools/doc_symbols.py", "--docs", self.path("docs/data"), "--out", self.path("out"),
                           "CoreGraphics", "AudioToolbox")
        self.assertEqual(rc, 0, out + err)
        rows = [l.split() for l in read(self.path("out/CoreGraphics.txt")).splitlines() if l and not l.startswith("#")]
        self.assertEqual(rows, [["_CGStream", "func", "-", "coregraphics/cgstream"],
                                ["_kCGStream", "data", "-", "coregraphics/kcgstream"]])
        rows = [l.split() for l in read(self.path("out/AudioToolbox.txt")).splitlines() if l and not l.startswith("#")]
        self.assertEqual(rows, [["_ATNew", "func", "26.0", "audiotoolbox/atnew"],
                                ["_ATOld", "func", "-", "audiotoolbox/atold"]])

    def test_warns_of_pages_that_are_referred_to_and_missing(self):
        self.page("coregraphics/cgfoo(_:)", "c:@F@CGFoo", ["Core Graphics"],
                  refs=["CoreGraphics/CGGone", "CoreGraphics/CGKnown404", "CoreGraphics/CGFoo(_:)",
                        "CoreGraphics/CGType/member", "Metal/MTLGone"])
        self.write("docs/data/coregraphics/cgknown404.json.404", "")
        args = ["tools/doc_symbols.py", "--docs", self.path("docs/data"), "--out", self.path("out"), "CoreGraphics"]
        rc, out, err = run(*args)
        self.assertEqual(rc, 0, out + err)
        # a page of another directory and a page below a page are not named; one that answered 404 is known
        self.assertIn("1 pages that the documentation refers to are not in the cache (fetch them): coregraphics/cggone",
                      err)
        self.write("docs/data/coregraphics/cggone.json", "{}")
        rc, out, err = run(*args)
        self.assertEqual((rc, err), (0, ""))
        # the other directory of --docs has the page
        os.remove(self.path("docs/data/coregraphics/cggone.json"))
        self.write("more/coregraphics/cggone.json", "{}")
        rc, out, err = run("tools/doc_symbols.py", "--docs", self.path("docs/data"), "--docs", self.path("more"),
                           "--out", self.path("out"), "CoreGraphics")
        self.assertEqual((rc, err), (0, ""))

    def test_core_foundation_leaves_out_names_that_headers_mention(self):
        self.page("corefoundation/cffoo(_:)", "c:@F@CFFoo", ["Core Foundation"], "10.5")
        self.page("corefoundation/cfinline(_:)", "c:@F@CFInline", ["Core Foundation"])
        self.page("corefoundation/kcfdeclared", "c:@kCFDeclared", ["Core Foundation"], kind="var")
        self.page("corefoundation/kcfincomment", "c:@kCFInComment", ["Core Foundation"], kind="var")
        self.write("hdr/CFX.h", "/* a name in a comment counts as mentioned: kCFInComment */\nCF_INLINE int CFInline(void) { return 0; }\nextern int kCFDeclared;\n")
        rc, out, err = run("tools/doc_symbols.py", "--docs", self.path("docs/data"), "--out", self.path("out"),
                           "CoreFoundation")
        self.assertEqual(rc, 2, out + err)  # --headers is needed
        rc, out, err = run("tools/doc_symbols.py", "--docs", self.path("docs/data"), "--out", self.path("out"),
                           "--headers", self.path("hdr"), "CoreFoundation")
        self.assertEqual(rc, 0, out + err)
        rows = [l.split() for l in read(self.path("out/CoreFoundation.txt")).splitlines() if l and not l.startswith("#")]
        self.assertEqual(rows, [["_CFFoo", "func", "10.5", "corefoundation/cffoo(_:)"]])


class ApplyDiff(Tmp):
    PATCH = "--- a/x.h\n+++ b/x.h\n@@ -3,3 +3,4 @@\n c\n d\n+new\n e\n"

    def test_applies_at_another_line_and_refuses_a_mismatch(self):
        p = self.write("p.diff", self.PATCH)
        self.write("d/x.h", "a\nb\nz\nc\nd\ne\nf\n")   # the context is two lines further down
        rc, out, err = run("apply_diff.py", self.path("d"), p)
        self.assertEqual(rc, 0, err)
        self.assertEqual(read(self.path("d/x.h")), "a\nb\nz\nc\nd\nnew\ne\nf\n")
        self.write("d/x.h", "a\nb\nz\nq\nd\ne\nf\n")
        rc, out, err = run("apply_diff.py", self.path("d"), p)
        self.assertEqual(rc, 1)
        self.assertIn("does not match", err)
        self.assertEqual(read(self.path("d/x.h")), "a\nb\nz\nq\nd\ne\nf\n")

    def test_the_patch_of_data_CF_applies_to_headers_that_it_changes(self):
        for name, least in (("additions.patch", 7), ("typed.patch", 13)):
            files = re.findall(r"^\+\+\+ b/(\S+)", read(os.path.join(DATA, "CF", name)), re.M)
            self.assertEqual(files, sorted(files), name)
            self.assertGreaterEqual(len(files), least, name)


class DataFileReaders(Tmp):
    def test_readers(self):
        p = self.write("s.txt", "# head\n_a   # source\n\n  _b\n# _c\n")
        self.assertEqual(data_files.read_symbols(p), ["_a", "_b"])
        p = self.write("m.txt", "# c\nxnu xnu-1 " + "a" * 40 + " release\nsqlite https://x/s.zip " + "b" * 64 +
                       "\nxz https://x/xz v1 " + "c" * 40 + "\n")
        rows, sq = data_files.read_manifest(p)
        self.assertEqual(rows, [["xnu", "xnu-1", "a" * 40, "release"]])
        self.assertEqual(sq, ("https://x/s.zip", "b" * 64))
        self.assertEqual(data_files.read_manifest_xz(p), ("https://x/xz", "v1", "c" * 40))
        p = self.write("r.txt", "10.13 16.0.6 core 17G65 10.13 i386,x86_64 -\n14.3 16.0.6 full,core 23D56 11.0 x86_64,arm64 full default\n")
        self.assertEqual(data_files.read_releases(p), [("10.13", "16.0.6", ["core"], "17G65", "10.13", ["i386", "x86_64"], False, []),
                                                       ("14.3", "16.0.6", ["full", "core"], "23D56", "11.0", ["x86_64", "arm64"], True, ["full"])])


class DataFiles(unittest.TestCase):
    def manifests(self):
        d = os.path.join(DATA, "manifests")
        return {n: read(os.path.join(d, n)).splitlines() for n in sorted(os.listdir(d)) if n.endswith(".txt")}

    def test_manifests(self):
        ms = self.manifests()
        self.assertGreaterEqual(len(ms), 7)
        # the manifests of the releases with a full SDK list the same projects; those of the
        # core-only releases list the same projects but those that only the full SDK uses
        full = {"macos-%s.txt" % r[0].replace(".", "") for r in
                data_files.read_releases(os.path.join(DATA, "releases.txt")) if "full" in r[2]}
        names0 = {True: None, False: None}
        for n, lines in ms.items():
            self.assertRegex(n, r"^macos-\d+\.txt$")
            self.assertTrue(lines[0].startswith("# osxcross-open-sdk: pinned sources for macOS "), n)
            names = []
            for l in lines:
                if not l.strip() or l.startswith("#"):
                    continue
                f = l.split()
                if f[0] == "sqlite":
                    self.assertEqual(len(f), 3)
                    self.assertRegex(f[2], r"^[0-9a-f]{64}$")
                    continue
                if f[0] == "xz":
                    self.assertEqual(len(f), 4)
                    self.assertTrue(f[1].startswith("https://"), l)
                    self.assertRegex(f[3], r"^[0-9a-f]{40}$")
                    continue
                self.assertEqual(len(f), 4, l)
                self.assertRegex(f[2], r"^[0-9a-f]{40}$", l)
                self.assertIn(f[3], ("release", "fixed", "devtools", "page", "earlier", "first", "pinned"))
                self.assertTrue(f[1].startswith(f[0] + "-"), l)
                names.append(f[0])
            self.assertEqual(len(names), len(set(names)), n)
            for only_old in ("libstdcxx", "Csu", "keymgr"):   # (libstdcxx: macOS 10.9 to 10.13, Csu: 10.9 to 10.15, keymgr: 10.9 to 10.15)
                if only_old in names:
                    names.remove(only_old)
            if names0[n in full] is None:
                names0[n in full] = names
            self.assertEqual(names, names0[n in full], n)
            self.assertIn("xnu", names)
        self.assertTrue(names0[True] and names0[False])
        self.assertEqual([x for x in names0[True] if x in names0[False]], names0[False])

    def test_doc_symbol_lists(self):
        # data/symbols/doc/: "<symbol> <kind> <macOS> <page> [gnustep-gui]", sorted, every symbol once,
        # every list a framework of data/libraries.txt
        d = os.path.join(DATA, "symbols", "doc")
        libs = set(data_files.read_libraries(os.path.join(DATA, "libraries.txt")))
        seen = {}
        for n in sorted(os.listdir(d)):
            self.assertTrue(n.endswith(".txt"), n)
            self.assertIn(n[:-4], libs)
            names = []
            for l in read(os.path.join(d, n)).splitlines():
                if not l or l.startswith("#"):
                    continue
                f = l.split()
                self.assertIn(len(f), (4, 5), l)
                self.assertRegex(f[0], r"^_[A-Za-z_][A-Za-z0-9_]*$", l)
                self.assertIn(f[1], ("func", "data"), l)
                self.assertRegex(f[2], r"^(-|\d+(\.\d+)*)$", l)
                if len(f) == 5:
                    self.assertEqual(f[4], "gnustep-gui", l)
                self.assertNotIn(f[0], seen, "%s: also in %s" % (l, seen.get(f[0])))
                seen[f[0]] = n
                names.append(f[0])
            self.assertEqual(names, sorted(names), n)

    def test_framework_install_names_are_paths_of_versions(self):
        # a framework's install name is /System/Library/Frameworks/N.framework/Versions/V/N (the layout of fw_layout)
        libs = data_files.read_libraries(os.path.join(DATA, "libraries.txt"))
        fws = {k: v for k, v in libs.items() if v[0].startswith("/System/Library/Frameworks/")}
        self.assertIn("Cocoa", fws)
        for k, v in fws.items():
            self.assertRegex(v[0], r"^/System/Library/Frameworks/%s\.framework/Versions/[A-Z]/%s$" % (k, k), k)

    def test_releases_and_libcxx_versions(self):
        llvm = data_files.read_libcxx_versions(os.path.join(DATA, "libcxx-versions.txt"))
        rel = data_files.read_releases(os.path.join(DATA, "releases.txt"))
        versions = [r[0] for r in rel]
        self.assertEqual(len(versions), len(set(versions)))
        self.assertEqual(versions, sorted(versions, key=lambda v: [int(x) for x in v.split(".")]))
        self.assertEqual(sum(1 for r in rel if r[6]), 1, "one default release")
        manifest_versions = {lines[0].split("macOS ")[1] for lines in self.manifests().values()}
        self.assertEqual(set(versions), manifest_versions, "every release has a manifest and every manifest a line")
        for v, libcxx, variants, build, mintarget, archs, _, published in rel:
            self.assertRegex(mintarget, r"^[0-9]+\.[0-9]+$", v)
            self.assertFalse([a for a in archs if a not in ("i386", "x86_64", "arm64")], v)
            self.assertIn(len(archs), (1, 2), v)
            self.assertIn(libcxx, llvm, v)
            self.assertIn("core", variants, v)
            self.assertTrue(set(variants) <= {"full", "core"}, v)
            self.assertTrue(set(published) <= set(variants), v)
            self.assertRegex(build, r"^([0-9]{2}[A-Z][0-9]+[a-z]?)?$", v)
        for v, c in llvm.items():
            self.assertRegex(c, r"^[0-9a-f]{40}$")

    def test_library_versions(self):
        libs = data_files.read_libraries(os.path.join(DATA, "libraries.txt"))
        rels = {r[0] for r in data_files.read_releases(os.path.join(DATA, "releases.txt"))}
        for (name, rel), (cur, compat, src) in data_files.read_library_versions(
                os.path.join(DATA, "library-versions.txt")).items():
            self.assertIn(name, libs)
            self.assertIn(rel, rels | {"ios10.3", "ios4.2"})
            self.assertTrue(src, name)
        self.assertEqual(data_files.library_values(DATA, "libz.1", "10.15"), ("/usr/lib/libz.1.dylib", "1.2.11", "1"))
        self.assertEqual(data_files.library_values(DATA, "libz.1", "26.5")[1], libs["libz.1"][1])

    def test_frameworks_table(self):
        # every framework of data/libraries.txt has a line, the frameworks with headers or own code of the step
        # (lib/frameworks.sh does not ask the table whether to make them) are older than every release
        libs = data_files.read_libraries(os.path.join(DATA, "libraries.txt"))
        fws = {w[0]: w[1:] for w in data_files.lines(os.path.join(DATA, "frameworks.txt"))}
        self.assertEqual(set(fws), {n for n, v in libs.items() if v[0].startswith("/System/Library/Frameworks/")})
        oldest = data_files.read_releases(os.path.join(DATA, "releases.txt"))[0][0]
        for n in ("CoreFoundation", "IOKit", "DiskArbitration", "Security", "SystemConfiguration", "OpenGL",
                  "CoreServices", "Cocoa"):
            self.assertTrue(fws[n][0] == "-" or not version_lt(oldest, fws[n][0]), n)
        for n, cols in fws.items():
            self.assertEqual(len(cols), 1, n)
            self.assertRegex(cols[0], r"^(-|\d+\.\d+)$", n)

    def test_libraries_table(self):
        names = set()
        manifest_projects = {l.split()[0] for l in self.manifests()["macos-265.txt"] if l and not l.startswith("#")}
        manifest_projects.add("libstdcxx")   # (only the manifests of macOS 10.9 to 10.13 have it)
        for l in read(os.path.join(DATA, "libraries.txt")).splitlines():
            if not l.strip() or l.startswith("#"):
                continue
            f = l.split()
            self.assertGreaterEqual(len(f), 5, l)
            self.assertNotIn(f[0], names)
            names.add(f[0])
            self.assertTrue(f[1].startswith("/"), l)
            cur = f[2]
            if cur.startswith("tag:"):
                self.assertIn(cur[4:], manifest_projects)
            else:
                self.assertRegex(cur, r"^\d+(\.\d+){0,2}$", l)
            self.assertRegex(f[3], r"^\d+(\.\d+){0,2}$", l)
        for n in ("libSystem.B", "libc++.1", "libc++abi", "libresolv.9", "CoreFoundation", "Foundation"):
            self.assertIn(n, names)

    # a source: a path (Libc/gen/x.c, clang's lib/CodeGen/...) or a file name (objc-abi.h)
    SOURCE = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_./-]*[A-Za-z0-9_]|\b[A-Za-z0-9_-]+\.(h|c|cpp|mm|s|td|exp)\b")

    def test_symbol_lists_name_a_source(self):
        """Every symbol of every list of data/symbols/ has a source: the comment on its
        line or the last comment before it (a comment that continues on the next
        lines counts as one) names a file.  The lists of data/symbols/doc/ name a page in a
        column (test_doc_symbol_lists)."""
        files = sorted(f for f in os.listdir(os.path.join(DATA, "symbols")) if f.endswith(".txt"))
        self.assertGreaterEqual(len(files), 6)
        for fn in files:
            named = cont = False
            for l in read(os.path.join(DATA, "symbols", fn)).splitlines():
                if not l.strip():
                    cont = False
                    continue
                sym, _, comment = l.partition("#")
                if comment:
                    named = bool(self.SOURCE.search(comment)) or (cont and named)
                cont = bool(comment)
                if sym.strip():
                    self.assertTrue(named, "%s: %s has no source" % (fn, l.strip()))

    def test_xpc_list_fits_the_header(self):
        """data/symbols/libsystem-xpc.txt: the names that xpc/xpc.h declares, each with the
        release of its API_AVAILABLE (doc) or none (webkit, the variables behind the macros)"""
        hdr = read(os.path.join(DATA, "headers", "usr", "include", "xpc", "xpc.h"))
        hdr = re.sub(r"^#.*$", "", re.sub(r"/\*.*?\*/", "", hdr, flags=re.S), flags=re.M)
        avail = {}
        for decl in hdr.split(";"):
            m = re.search(r"\b(_?xpc_[a-z0-9_]+|XPC_[A-Z0-9_]+)\s*(\([^()]*(\([^()]*\)[^()]*)*\))?\s*(__dead2)?\s*$", decl)
            if m and not re.search(r"\btypedef\b|\benum\b", decl):
                v = re.search(r"API_AVAILABLE\(macos\(([0-9.]+)\)\)", decl)
                avail["_" + m.group(1)] = v.group(1) if v else "-"
        rows = data_files.lines(os.path.join(DATA, "symbols", "libsystem-xpc.txt"))
        self.assertEqual({r[0]: r[1] for r in rows}, avail)
        for r in rows:
            self.assertEqual(len(r), 3, r)
            self.assertEqual(r[2], "webkit" if r[1] == "-" else "doc", r)

    def test_fsevents_list_fits_the_header(self):
        """data/symbols/CoreServices-fsevents.txt: the functions that CoreServices/FSEvents.h
        declares, each with the first release of its API_AVAILABLE or API_DEPRECATED"""
        hdr = read(os.path.join(DATA, "headers", "System", "Library", "Frameworks", "CoreServices.framework",
                                "Versions", "A", "Headers", "FSEvents.h"))
        hdr = re.sub(r"^#.*$", "", re.sub(r"/\*.*?\*/", "", hdr, flags=re.S), flags=re.M)
        avail = {}
        for decl in hdr.split(";"):
            m = re.search(r"\b(FSEvents?[A-Za-z]+)\s*\(", decl)
            if m and not re.search(r"\btypedef\b|\benum\b|\bstruct\b", decl):
                v = re.search(r"API_(?:AVAILABLE|DEPRECATED)\((?:\"[^\"]*\", )?macos\(([0-9.]+)", decl)
                avail["_" + m.group(1)] = v.group(1) if v else "-"
        rows = data_files.lines(os.path.join(DATA, "symbols", "CoreServices-fsevents.txt"))
        self.assertEqual({r[0]: r[1] for r in rows}, avail)
        for r in rows:
            self.assertEqual(r[2:], ["doc"], r)

    def test_coregraphics_headers_fit_the_symbol_list(self):
        """CoreGraphics/CGGeometry.h and CGAffineTransform.h: every function and constant is in
        data/symbols/doc/CoreGraphics.txt, with the same release and kind"""
        rows = {r[0]: (r[1], r[2]) for r in data_files.lines(os.path.join(DATA, "symbols", "doc", "CoreGraphics.txt"))}
        for name in ("CGGeometry.h", "CGAffineTransform.h"):
            hdr = read(os.path.join(DATA, "headers", "System", "Library", "Frameworks", "CoreGraphics.framework",
                                    "Versions", "A", "Headers", name))
            have = {}
            for m in re.finditer(r"^CF_EXPORT\b[^;(]*?\b(\w+)(\s*\([^;()]*\))?\s+API_AVAILABLE\(macos\(([0-9.]+)\)\);", hdr, re.M):
                have["_" + m.group(1)] = ("func" if m.group(2) else "data", m.group(3))
            self.assertTrue(have, name)
            self.assertEqual(len(have), len(re.findall(r"^CF_EXPORT\b", hdr, re.M)), name)
            self.assertEqual(have, {n: rows.get(n) for n in have}, name)

    def test_own_headers_have_a_license(self):
        for root, _, files in os.walk(os.path.join(DATA, "headers")):
            for fn in files:
                self.assertIn("SPDX-License-Identifier: 0BSD", read(os.path.join(root, fn)), fn)

    def test_own_files(self):
        """data/headers/ has exactly the files that data/own-files.txt copies"""
        own = data_files.read_own_files(os.path.join(DATA, "own-files.txt"))
        copied = set()
        for p, var, how, _ in own:
            self.assertIn(var, ("all", "full"), p)
            self.assertIn(how, ("written", "copied", "fallback"), p)
            if how != "written":
                copied.add(p)
        have = set()
        for root, _, files in os.walk(os.path.join(DATA, "headers")):
            for fn in files:
                have.add(os.path.relpath(os.path.join(root, fn), os.path.join(DATA, "headers")))
        self.assertEqual(copied, have)


class Availability(Tmp):
    TEXT = """TranslationUnitDecl 0x1 <<invalid sloc>> <invalid sloc>
|-TypedefDecl 0x2 <<invalid sloc>> <invalid sloc> implicit __int128_t '__int128'
| `-BuiltinType 0x3 '__int128'
|-FunctionDecl 0x4 <a.h:1:1, col:71> col:12 f 'int (void)' extern
| `-AvailabilityAttr 0x5 <col:35, col:69> macos 11.0 0 0 "" "" 0
|-FunctionDecl 0x6 prev 0x4 <line:2:1, col:18> col:12 f 'int (void)' extern
| `-AvailabilityAttr 0x7 <line:1:35, col:69> Inherited macos 11.0 0 0 "" "" 0
|-VarDecl 0x8 <<scratch space>:2:1, col:12> col:12 g 'int' extern
| `-AvailabilityAttr 0x9 <<scratch space>:3:30, col:62> macosx 10.4 0 0 "" "" 0
|-ObjCInterfaceDecl 0xa <line:7:55, line:8:2> line:7:66 Bar
| `-AvailabilityAttr 0xb <col:16, col:51> macos 10.16 0 0 "" "" 0
`-FunctionDecl 0xc <line:9:1, col:110> col:5 h 'int (void)'
  |-AvailabilityAttr 0xd <col:28, col:59> ios 5.0 0 0 "" "" 0
  `-AvailabilityAttr 0xe <col:78, col:108> macos 0 0 0 Unavailable "" "" 0
"""

    def test_text_dump(self):
        m = load("clang_scan")
        self.assertEqual(m.macos_introduced(self.TEXT), [None, (11, 0), (11, 0), (10, 4), (11, 0), None])

    def test_unavailable(self):
        m = load("clang_scan")
        attr = "| |-AvailabilityAttr 0x5 <col:35, col:69> %s 0 0 0 Unavailable \"\" \"\" 0\n"
        text = ("|-FunctionDecl 0x4 <a.h:1:1, col:71> col:12 mac 'int (void)' extern\n" + attr % "ios" + attr % "Implicit tvos" +
                "|-FunctionDecl 0x6 <a.h:2:1, col:71> col:12 fork 'int (void)' extern\n" + attr % "tvos" + attr % "watchos" +
                "|-FunctionDecl 0x7 <a.h:3:1, col:71> col:12 f 'int (void)' extern\n")
        self.addCleanup(m.configure, "macos")
        self.assertEqual(m.unavailable(text), [False] * 3)
        for os_name, want in (("ios", True), ("tvos", True), ("watchos-simulator", False)):
            m.configure(os_name)
            self.assertEqual(m.unavailable(text), [want, False, False], os_name)

    def test_release_key(self):
        m = load("clang_scan")
        self.assertEqual(m.release_key("10.15.4"), (10, 15))
        self.assertEqual(m.release_key("10.16"), (11, 0))
        self.assertEqual(m.release_key("26"), (26, 0))
        # a release counts with its point releases
        self.assertFalse(m.release_key("10.15.6") > m.release_key("10.15"))

    def test_scan_target(self):
        m = load("clang_scan")
        self.assertEqual([m.scan_target(r) for r in ("10.9", "10.15", "11.3", "13.3", "26.5")],
                         ["10.9", "10.15", "14.0", "14.0", "14.0"])

    def test_min_required_value(self):
        # clang's __MAC_OS_X_VERSION_MIN_REQUIRED: four digits before macOS 10.10, six from 10.10 on
        m = load("clang_scan")
        self.assertEqual([m.min_required_value(v) for v in ("10.9", "10.9.5", "10.10", "10.15.4", "14.0")],
                         ["1090", "1095", "101000", "101504", "140000"])

    def test_header_scan_of_objective_c(self):
        clang = shutil.which("clang")
        if not clang:
            self.skipTest("no clang")
        self.write("sdk/usr/include/mach/message.h", "int mach_f(void);\n")
        self.write("sdk/usr/include/objc/message.h", "#include <mach/message.h>\n@class NSString;\nint objc_f(void);\n"
                   "@interface Root\n- (void)m;\n@end\n@interface Sub : Root\n@end\n")
        out = self.path("out")
        rc, _, err = run("header_syms.py", self.path("sdk"), clang, out, "--flags=-x objective-c", "--archs", "arm64", "--macos",
                         "14.3", "objc/message.h")
        self.assertEqual(rc, 0, err)
        self.assertEqual(read(out).split("\n")[:-1], ["arm64 _OBJC_CLASS_$_Root", "arm64 _OBJC_CLASS_$_Sub", "arm64 _objc_f"])

    def test_header_scan_leaves_out_later_declarations(self):
        clang = shutil.which("clang")
        if not clang:
            self.skipTest("no clang")
        sdk = self.path("sdk")
        self.write("sdk/usr/include/x.h", "int old_f(void) __attribute__((availability(macos,introduced=10.9)));\n"
                   "int new_f(void) __attribute__((availability(macos,introduced=11.0)));\nint plain_f(void);\n"
                   "extern int new_v __attribute__((availability(macosx,introduced=10.16)));\n")
        out = self.path("out")
        rc, _, err = run("header_syms.py", sdk, clang, out, "--archs", "x86_64", "--macos", "10.15", "x.h")
        self.assertEqual(rc, 0, err)
        self.assertEqual(read(out), "x86_64 _old_f\nx86_64 _plain_f\n")
        rc, _, err = run("header_syms.py", sdk, clang, out, "--archs", "x86_64", "--macos", "11.3", "x.h")
        self.assertEqual(rc, 0, err)
        self.assertEqual(read(out), "x86_64 _new_f\nx86_64 _new_v\nx86_64 _old_f\nx86_64 _plain_f\n")


class LegacyAvailability(Tmp):
    def test_defines_only_what_is_missing(self):
        inc = self.path("inc")
        self.write("inc/AvailabilityInternalLegacy.h",
                   "#define __AVAILABILITY_INTERNAL__MAC_10_5_DEP__MAC_10_12_MSG(_msg) x\n")
        h = self.write("h/a.h", "/* c */\n#include <b.h>\n"
                       "int f(void) __OSX_AVAILABLE_BUT_DEPRECATED_MSG(__MAC_10_5, __MAC_10_12, __IPHONE_NA, __IPHONE_NA, \"x\");\n"
                       "int g(void) __OSX_AVAILABLE_BUT_DEPRECATED_MSG(__MAC_10_5, __MAC_10_13, __IPHONE_NA, __IPHONE_NA,\n"
                       "  \"y\");\nint k(void) __OSX_AVAILABLE_BUT_DEPRECATED(__MAC_10_0, __MAC_10_14_4, __IPHONE_NA, __IPHONE_NA);\n")
        same = self.write("h/b.h", "#include <c.h>\nint z(void);\n")
        rc, out, err = run("legacy_availability.py", inc, h, same)
        self.assertEqual((rc, out.split()), (0, [h]), err)
        t = read(h)
        self.assertTrue(t.startswith("/* c */\n#ifndef __AVAILABILITY_INTERNAL__MAC_10_0_DEP__MAC_10_14_4\n"
                                     "#define __AVAILABILITY_INTERNAL__MAC_10_0_DEP__MAC_10_14_4 "
                                     "__attribute__((availability(macosx,introduced=10.0,deprecated=10.14.4)))\n#endif\n"
                                     "#ifndef __AVAILABILITY_INTERNAL__MAC_10_5_DEP__MAC_10_13_MSG\n"
                                     "#define __AVAILABILITY_INTERNAL__MAC_10_5_DEP__MAC_10_13_MSG(_msg) "
                                     "__attribute__((availability(macosx,introduced=10.5,deprecated=10.13,message=_msg)))\n"
                                     "#endif\n#include <b.h>\n"), t)
        self.assertNotIn("DEP__MAC_10_12_MSG\n#define", t)
        self.assertEqual(read(same), "#include <c.h>\nint z(void);\n")
        # again: nothing is added twice
        rc, out, err = run("legacy_availability.py", inc, h)
        self.assertEqual((rc, out), (0, ""), err)


class DerivedCxxSymbols(unittest.TestCase):
    """cxx_derived_syms.derive(), with the compiler, llvm-nm and the ABI lists replaced"""

    def derive(self, abi, ref, own, typeinfo_list=None):
        m = load("cxx_derived_syms")
        m.sources = lambda root: ["a.cpp"]
        m.find_nm = lambda clang: "nm"
        m.compile_all = lambda clang, root, stage, target, outdir, files, may_fail: {"a.cpp": target}
        m.defined = lambda nm, objs: set({"ref-t": ref, "own-t": own}[objs[0]])
        m.abilist = lambda root, arch: set(abi[arch])
        return m.derive("root", "stage", "clang", "arm64_32", "own-t", "arm64", "ref-t", typeinfo_list=typeinfo_list)

    def test_other_width(self):
        got = self.derive({"arm64": ["__Zfl", "__Zg", "__Zlisted"]}, ["__Zfl", "__Zg"], ["__Zfx", "__Zg"])
        self.assertEqual(got, {"__Zfx", "__Zg", "__Zlisted"})

    def test_typeinfo_that_only_the_architecture_has(self):
        abi = {"arm64": [], "x86_64": ["__ZTI1a"]}
        got = self.derive(abi, [], ["__ZTI1a", "__ZTS1b", "__Zf"], typeinfo_list="x86_64")
        self.assertEqual(got, {"__ZTI1a", "__Zf"})


class TargetConditionals(unittest.TestCase):
    """The two TargetConditionals.h (macOS SDKs and the others) give the same values for macOS"""

    def values(self, clang, header, arch):
        r = subprocess.run([clang, "-target", arch + "-apple-macos11", "-nostdinc", "-E", "-dM", "-x", "c", header],
                           capture_output=True, text=True, check=True)
        return {w[1]: w[2:] for w in (l.split() for l in r.stdout.splitlines())
                if len(w) > 1 and w[1].startswith("TARGET_")}

    def test_same_macos_values(self):
        clang = shutil.which("clang")
        if clang is None:
            self.skipTest("no clang")
        mac, other = (os.path.join(DATA, d, "usr", "include", "TargetConditionals.h")
                      for d in ("headers", "headers-embedded"))
        for arch in ("x86_64", "arm64", "i386"):
            a, b = self.values(clang, mac, arch), self.values(clang, other, arch)
            self.assertIn("TARGET_OS_OSX", a)
            self.assertEqual(a, b, arch)


if __name__ == "__main__":
    unittest.main()


class SdkCheckVersionTest(unittest.TestCase):
    """tests/sdk-check.py: the version in the directory name must match the files"""

    def make_sdk(self, tmp, dirver, ver):
        sdk = os.path.join(tmp, "MacOSX%s.sdk" % dirver)
        os.makedirs(os.path.join(sdk, "System/Library/CoreServices"))
        with open(os.path.join(sdk, "SDKSettings.json"), "w") as f:
            json.dump({"Version": ver, "CanonicalName": "macosx" + ver}, f)
        with open(os.path.join(sdk, "OpenSDK.json"), "w") as f:
            json.dump({"macos": {"version": ver}}, f)
        with open(os.path.join(sdk, "SDKSettings.plist"), "w") as f:
            f.write("<dict><key>Version</key>\n<string>%s</string></dict>" % ver)
        with open(os.path.join(sdk, "System/Library/CoreServices/SystemVersion.plist"), "w") as f:
            f.write("<dict><key>ProductVersion</key><string>%s</string></dict>" % ver)
        return sdk

    def errors(self, dirver, ver):
        spec = importlib.util.spec_from_file_location("sdk_check", os.path.join(ROOT, "tests", "sdk-check.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        with tempfile.TemporaryDirectory() as tmp:
            rep = mod.Report()
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                mod.check_versions(self.make_sdk(tmp, dirver, ver), rep)
            return rep.errors, out.getvalue()

    def test_matching(self):
        self.assertEqual(self.errors("26.5", "26.5")[0], 0)

    def test_other_version_in_the_files(self):
        n, out = self.errors("14.3", "26.5")
        self.assertEqual(n, 5)
        self.assertIn("MacOSX14.3.sdk", out)
        self.assertIn("SystemVersion.plist ProductVersion is 26.5", out)


class SdkCheckStartupObjects(Tmp):
    """tests/sdk-check.py: an SDK for a low target has every startup object that Clang can ask for, valid, with the
    architectures of the SDK, and the license of Csu"""

    @staticmethod
    def thin(cpu):
        """a small valid relocatable object: header, one segment command, 16 bytes of contents"""
        import struct
        cmd = struct.pack("<II16sQQQQIIII", 0x19, 72, b"", 0, 16, 104, 16, 7, 7, 0, 0)
        return struct.pack("<IIIIIIII", 0xFEEDFACF, cpu, 3, 1, 1, len(cmd), 0, 0) + cmd + b"\x90" * 16

    def fat(self, cpus):
        import struct
        blobs = [self.thin(c) for c in cpus]
        head = struct.pack(">II", 0xCAFEBABE, len(cpus))
        off = 4096
        body = b""
        for c, b in zip(cpus, blobs):
            head += struct.pack(">IIIII", c, 3, off + len(body), len(b), 12)
            body += b + b"\0" * (4096 - len(b))
        return head + b"\0" * (4096 - len(head)) + body

    def check(self, low, archs, objects, license=True, version="10.14"):
        mod = load("sdk-check", os.path.join(ROOT, "tests"))
        sdk = self.path("MacOSX10.9.sdk")
        shutil.rmtree(sdk, ignore_errors=True)
        os.makedirs(os.path.join(sdk, "usr", "lib"))
        lic = os.path.join(sdk, "usr", "share", "licenses", "open-sdk", "Csu")
        os.makedirs(lic)
        if license:
            self.write(os.path.join(lic, "LICENSE.txt"), "x")
        with open(os.path.join(sdk, "SDKSettings.json"), "w") as f:
            json.dump({"Version": version,
                       "SupportedTargets": {"macosx": {"MinimumDeploymentTarget": low, "Archs": archs}}}, f)
        for name, data in objects.items():
            with open(os.path.join(sdk, "usr", "lib", name), "wb") as f:
                f.write(data)
        rep = mod.Report()
        with contextlib.redirect_stdout(io.StringIO()):
            mod.check_startup_objects(sdk, rep)
        return rep.errors

    def test_objects(self):
        i386, x64 = self.thin(7), self.thin(0x01000007)
        fat = self.fat([7, 0x01000007])
        both = ["i386", "x86_64", "x86_64h"]
        all_ = {n: fat for n in ("crt1.10.6.o", "gcrt1.o")}
        self.assertEqual(self.check("10.9", both, {}), 0)
        self.assertEqual(self.check("10.6", both, {}), 2)                       # crt1.10.6.o and gcrt1.o missing
        self.assertEqual(self.check("10.6", both, all_), 0)
        self.assertEqual(self.check("10.8", both, {"gcrt1.o": fat}), 0)         # -pg below 10.9
        self.assertEqual(self.check("10.8", both, {"gcrt1.o": fat, "crt1.10.6.o": fat}), 1)   # not needed
        self.assertEqual(self.check("10.6", both, {"crt1.10.6.o": fat}), 1)     # gcrt1.o missing
        self.assertEqual(self.check("10.6", both, dict(all_, **{"crt1.10.6.o": x64})), 1)
        self.assertEqual(self.check("10.6", ["x86_64", "x86_64h"], {n: x64 for n in all_}), 0)
        self.assertEqual(self.check("10.5", both, all_), 3)                     # crt1.10.5.o, dylib1.10.5.o, bundle1.o
        self.assertEqual(self.check("10.6", both, dict(all_, **{"gcrt1.o": i386})), 1)

    def test_the_csu_of_10_15_has_no_gcrt1(self):
        x64 = self.thin(0x01000007)
        crt1 = {"crt1.10.6.o": x64}
        self.assertEqual(self.check("10.6", ["x86_64"], crt1, version="10.15"), 0)
        self.assertEqual(self.check("10.6", ["x86_64"], crt1, version="10.14"), 1)
        self.assertEqual(self.check("10.6", ["x86_64"], {}, version="10.15"), 1)      # crt1.10.6.o missing
        self.assertEqual(self.check("10.6", ["x86_64"], dict(crt1, **{"gcrt1.o": x64}), version="10.15"), 1)

    def test_a_cut_off_object_and_an_empty_license_are_errors(self):
        x64 = self.thin(0x01000007)
        ok = {"crt1.10.6.o": x64, "gcrt1.o": x64}
        self.assertEqual(self.check("10.6", ["x86_64"], ok), 0)
        # the 8-byte prefix of a Mach-O file, a file cut after the header, an executable instead of an object
        self.assertEqual(self.check("10.6", ["x86_64"], dict(ok, **{"crt1.10.6.o": x64[:8]})), 1)
        self.assertEqual(self.check("10.6", ["x86_64"], dict(ok, **{"gcrt1.o": x64[:40]})), 1)
        exe = bytearray(x64)
        exe[12] = 2
        self.assertEqual(self.check("10.6", ["x86_64"], dict(ok, **{"gcrt1.o": bytes(exe)})), 1)
        fat = self.fat([7, 0x01000007])
        both = {n: fat for n in ok}
        self.assertEqual(self.check("10.6", ["i386", "x86_64"], both), 0)
        self.assertEqual(self.check("10.6", ["i386", "x86_64"], dict(both, **{"gcrt1.o": fat[:5000]})), 1)
        # no license, or an empty license directory
        self.assertEqual(self.check("10.6", ["i386", "x86_64"], both, license=False), 1)


class SdkCheckAllow(Tmp):
    """tests/sdk-check.py --update-allow: the shared and the per-release allow lists stay apart"""

    def setUp(self):
        super().setUp()
        self.mod = load("sdk-check", os.path.join(ROOT, "tests"))
        self.shared = os.path.join(self.tmp, "header-allow.txt")
        self.rel = os.path.join(self.tmp, "header-allow-10.9.txt")
        with open(self.shared, "w") as f:
            f.write("# head\na.h\n")

    def test_new_failures_go_to_the_release_list(self):
        with open(self.rel, "w") as f:
            f.write("# head\nb.h                                      # same\n")
        self.mod.update_allow(self.shared, self.rel, self.mod.read_allow(self.shared), ["c.h"])
        self.assertEqual(self.mod.read_allow(self.shared), {"a.h"})
        self.assertEqual(self.mod.read_allow(self.rel), {"b.h", "c.h"})
        self.assertIn("# same\nc.h ", read(self.rel))

    def test_without_a_release_list_to_the_shared_one(self):
        self.mod.update_allow(self.shared, self.rel, self.mod.read_allow(self.shared), ["c.h"])
        self.assertEqual(self.mod.read_allow(self.shared), {"a.h", "c.h"})
        self.assertFalse(os.path.exists(self.rel))


GL_XML = """<registry><comment>
Copyright 2013-2026 The Khronos Group Inc.
SPDX-License-Identifier: Apache-2.0
</comment>
<types>@TYPES@</types>
<enums namespace="GL"><enum value="0x0001" name="GL_A"/><enum value="0x0002" name="GL_OLD"/>
<enum value="0xFFFFFFFF" name="GL_ALL" type="u"/></enums>
<commands>
<command><proto>void <name>glOld</name></proto></command>
<command><proto>const <ptype>GLubyte</ptype> *<name>glStr</name></proto><param><ptype>GLenum</ptype> <name>n</name></param></command>
<command><proto>void <name>glExt</name></proto><param>const <ptype>GLfloat</ptype> *<name>v</name></param></command>
</commands>
<feature api="gl" name="GL_VERSION_1_0" number="1.0"><require><enum name="GL_A"/><enum name="GL_OLD"/>
<command name="glOld"/><command name="glStr"/></require></feature>
<feature api="gl" name="GL_VERSION_3_2" number="3.2"><require><enum name="GL_ALL"/></require>
<remove profile="core"><enum name="GL_OLD"/><command name="glOld"/></remove></feature>
<extensions><extension name="GL_X_ext" supported="gl"><require><enum name="GL_A"/><command name="glExt"/></require></extension></extensions>
</registry>
"""


class OpenGL(Tmp):
    def setUp(self):
        super().setUp()
        self.xml = os.path.join(self.tmp, "gl.xml")
        with open(self.xml, "w") as f:
            names = "GLenum GLboolean GLbitfield GLvoid GLbyte GLubyte GLshort GLushort GLint GLuint GLsizei GLfloat GLclampf GLdouble GLclampd GLchar GLintptr GLsizeiptr GLint64 GLuint64 GLsync".split()
            f.write(GL_XML.replace("@TYPES@", "".join("<type>typedef int <name>%s</name>;</type>" % n for n in names)))
        self.data = os.path.join(self.tmp, "data")
        os.mkdir(self.data)
        with open(os.path.join(self.data, "extensions.txt"), "w") as f:
            f.write("GL_X_ext|glExt|page\n")
        with open(os.path.join(self.data, "cgl-functions.txt"), "w") as f:
            f.write("OpenGL.h|CGLError|CGLFoo|GLint x|a,b\n")
        with open(os.path.join(self.data, "cgl-enums.txt"), "w") as f:
            f.write("error kCGLNoError 0 a b\npfa kCGLPFAColorSize 8 a b\n")

    def test_profiles(self):
        R = load("gl_registry")
        reg = R.Registry(self.xml)
        legacy = reg.select((1, 0), (2, 1), "compatibility")
        self.assertEqual(legacy, [("GL_VERSION_1_0", ["GL_A", "GL_OLD"], ["glOld", "glStr"])])
        core = reg.select((1, 0), (4, 1), "core")
        self.assertEqual(core[0], ("GL_VERSION_1_0", ["GL_A"], ["glStr"]))
        self.assertEqual(core[1], ("GL_VERSION_3_2", ["GL_ALL"], []))
        self.assertEqual(reg.all_commands((4, 1)), ["glOld", "glStr"])
        self.assertEqual(reg.commands["glStr"].declaration(), "extern const GLubyte *glStr(GLenum n);")

    def test_headers_and_symbols(self):
        out = os.path.join(self.tmp, "h")
        rc, _o, err = run("write_opengl_headers.py", self.xml, self.data, out, "2026-01-01")
        self.assertEqual(rc, 0, err)
        gl = read(os.path.join(out, "gl.h"))
        self.assertIn("extern void glOld(void);", gl)
        self.assertIn("SPDX-License-Identifier: Apache-2.0", gl)
        gl3 = read(os.path.join(out, "gl3.h"))
        self.assertNotIn("glOld", gl3)
        self.assertIn("#define GL_ALL", gl3)
        self.assertIn("0xFFFFFFFFu", gl3)
        self.assertIn("extern void glExt(const GLfloat *v);", read(os.path.join(out, "glext.h")))
        self.assertIn("extern CGLError CGLFoo(GLint x);", read(os.path.join(out, "OpenGL.h")))
        self.assertIn("kCGLPFAColorSize = 8", read(os.path.join(out, "CGLTypes.h")))
        syms = os.path.join(self.tmp, "syms")
        rc, _o, err = run("opengl_syms.py", self.xml, self.data, syms)
        self.assertEqual(rc, 0, err)
        self.assertEqual(read(syms).split(), ["_CGLFoo", "_glExt", "_glOld", "_glStr"])

    def test_data_files(self):
        R = load("gl_registry")
        d = os.path.join(DATA, "opengl")
        enums = R.read_cgl_enums(os.path.join(d, "cgl-enums.txt"))
        names = [n for _g, n, _v in enums]
        self.assertEqual(len(names), len(set(names)))
        for _g, _n, v in enums:
            int(v, 0)
        for row in R.read_pipe_file(os.path.join(d, "cgl-functions.txt")):
            self.assertEqual(len(row), 5, row)
            self.assertGreaterEqual(len(row[4].split(",")), 2, row)
        for row in R.read_pipe_file(os.path.join(d, "extensions.txt")):
            self.assertEqual(len(row), 3, row)
        pin = data_files.lines(os.path.join(d, "registry.txt"))
        self.assertEqual(len(pin), 1)
        self.assertRegex(pin[0][4], r"^[0-9a-f]{64}$")
        self.assertIn("OpenGL", data_files.read_libraries(os.path.join(DATA, "libraries.txt")))
