#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Tests of the options and checks of make-open-sdk.sh that need neither network
# nor a compiler: tests/unit/test_options.sh
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
GEN=$HERE/../../make-open-sdk.sh
T=$(mktemp -d "${TMPDIR:-/tmp}/open-sdk-test.XXXXXX") || exit 2
T=$(cd "$T" && pwd -P) || exit 2   # the physical path (on macOS /var is a link): the script prints physical paths
trap 'rm -rf "$T"' EXIT
fail=0 n=0

# gen ARGS...: run the script in a clean environment; sets rc and out
gen() { out=$(cd "$T" && env -i HOME="$HOME" PATH=/usr/bin:/bin:/usr/sbin "$BASH" "$GEN" "$@" 2>&1); rc=$?; }
# genenv VAR=VALUE... -- ARGS...
genenv() { local e=(); while [ "$1" != -- ]; do e+=("$1"); shift; done; shift
  out=$(cd "$T" && env -i HOME="$HOME" PATH=/usr/bin:/bin:/usr/sbin ${e[@]+"${e[@]}"} "$BASH" "$GEN" "$@" 2>&1); rc=$?; }
check() { # description, condition result
  n=$((n + 1))
  if [ "$2" = ok ]; then echo "ok $n - $1"; else echo "not ok $n - $1"; echo "   rc=$rc out=$out" | head -5; fail=1; fi
}
has() { case $out in *"$1"*) echo ok;; *) echo no;; esac; }
isrc() { [ "$rc" = "$1" ] && echo ok || echo no; }

gen --help;                         check "--help works" "$(isrc 0)"
check "--help names --core" "$(has '--core')"
gen --version;                      check "--version prints the commit of the script" "$( printf '%s\n' "$out" | grep -Eq '^make-open-sdk\.sh ([0-9a-f]{7}(-modified)?|unknown)$' && echo ok || echo no)"
gen --bogus;                        check "an unknown option is refused (rc 2)" "$(isrc 2)"
gen -s nonsense;                    check "an unknown step is refused (rc 2)" "$(isrc 2)"
gen --macos x;                      check "a bad --macos is refused (rc 2)" "$(isrc 2)"
gen --macos 9.9 --show-config;      check "a release without manifest is refused" "$(isrc 1)"
check "  and lists the ones that exist" "$(has 26.5)"
gen --libcxx 1.2.3 --show-config;   check "an LLVM release that is not in the table is refused" "$(isrc 1)"
gen --libcxx abc;                   check "a bad --libcxx is refused (rc 2)" "$(isrc 2)"
gen -w;                             check "a missing value is refused (rc 2)" "$(isrc 2)"
gen --list-releases;                check "--list-releases works" "$(isrc 0)"
check "  the default is marked" "$(has '26.5'"$(printf '\t')"'libc++ 21.1.8'"$(printf '\t')"'(default)')"
gen --show-config;                  check "--show-config works" "$(isrc 0)"
check "  default macOS 26.5" "$(has 'macos 26.5')"
check "  full SDK by default" "$(has 'variant full')"
gen --show-config --core --macos 14.3 --libcxx=17.0.6
check "  --core, --macos, --libcxx=value" "$( [ "$(has 'variant core')$(has 'macos 14.3')$(has 'libcxx 17.0.6')" = okokok ] && echo ok || echo no)"
check "  the steps of --core have no libs" "$( case $out in (*"steps fetch host headers stubs cxx meta tarball"*) echo ok;; (*) echo no;; esac)"
gen --show-config --macos 10.13;     check "the full SDK of macOS 10.13 is refused (rc 2)" "$(isrc 2)"
check "  and the message names --core" "$(has 'use --core')"
gen --show-config --macos 10.13 --core; check "the core SDK of macOS 10.13 is taken" "$(isrc 0)"
gen --show-config --macos 14.3;     check "the full SDK of macOS 14.3 is taken" "$(isrc 0)"
gen --list-releases;                check "--list-releases marks the releases that have only the core SDK" "$(has "10.13"$'\t'"libc++ 16.0.6"$'\t'"(core SDK only)")"
# the variables of OSXCross' tools.sh do not matter
genenv SDK_VERSION=11.3 TARBALL_DIR=/nonexistent/tarballs WORK=/nonexistent/work LIBCXX_VERSION=16.0.6 CLANG=/nonexistent/clang -- --show-config
check "the variables of OSXCross are ignored" "$( [ "$(has 'macos 26.5')$(has 'libcxx 21.1.8')" = okok ] && case $out in (*nonexistent*) echo no;; (*) echo ok;; esac || echo no)"
genenv OPEN_SDK_WORK_DIR=/w1 OPEN_SDK_OUTPUT_DIR=/o1 OPEN_SDK_CLANG=/c1/clang -- --show-config
check "OPEN_SDK_* variables are read" "$( [ "$(has 'work /w1')$(has 'output /o1')$(has 'clang /c1/clang')" = okokok ] && echo ok || echo no)"
genenv OPEN_SDK_WORK_DIR=/w1 -- --show-config -w /w2 -o /o2
check "options win over the variables" "$( [ "$(has 'work /w2')$(has 'output /o2')" = okok ] && echo ok || echo no)"
gen --show-config -w rel/w -o rel/o
check "relative paths become absolute" "$( [ "$(has "work $T/rel/w")$(has "output $T/rel/o")" = okok ] && echo ok || echo no)"
# --clean only touches a directory that the script made
mkdir -p "$T/foreign"; : > "$T/foreign/keep"
gen -w "$T/foreign" --clean;        check "--clean refuses a foreign directory" "$(isrc 1)"
check "  and keeps its files" "$([ -f "$T/foreign/keep" ] && echo ok || echo no)"
mkdir -p "$T/mine/src" "$T/mine/stage"; : > "$T/mine/.open-sdk-work"; : > "$T/mine/src/clone"; : > "$T/mine/stage/x"
gen -w "$T/mine" --clean;           check "--clean works in its own directory" "$(isrc 0)"
check "  it keeps src/ and deletes the rest" "$([ -f "$T/mine/src/clone" ] && [ ! -e "$T/mine/stage" ] && echo ok || echo no)"
gen -w "$T/mine" --clean-all;       check "--clean-all works" "$(isrc 0)"
check "  it deletes the work directory" "$([ ! -e "$T/mine" ] && echo ok || echo no)"
gen -w "$T/gone" --clean;           check "--clean of a missing directory is not an error" "$(isrc 0)"

# --jobs
for bad in 0 -1 x 1.5 08 "" "2 3"; do
  gen --show-config --jobs "$bad"
  check "a bad --jobs '$bad' is refused (rc 2)" "$(isrc 2)"
done
gen --jobs;                           check "--jobs without a value is refused (rc 2)" "$(isrc 2)"
gen --show-config -j 4;               check "-j NUM is --jobs" "$(isrc 0)"
gen --show-config -j4;                check "-jNUM too" "$(isrc 0)"
for bad in -j0 -jx; do
  gen --show-config "$bad";           check "a bad '$bad' is refused (rc 2)" "$(isrc 2)"
done
gen -j;                               check "-j without a value is refused (rc 2)" "$(isrc 2)"
gen --help;                           check "--help names -j" "$(has '-j, --jobs')"
gen --show-config --jobs=4;           check "--jobs with one SDK is taken" "$(isrc 0)"
gen --show-config --jobs 99999999999999999999 --macos 14.3,26.5 --core
check "--show-config of a list with --jobs is done one after the other" "$( [ "$rc" = 0 ] && case $out in (*"macos 14.3"*"macos 26.5"*) echo ok;; (*) echo no;; esac || echo no)"

# --min-deployment-target
gen --show-config
check "the minimum deployment target is 11.0 by default" "$(has 'min-deployment-target 11.0')"
gen --show-config --min-deployment-target 10.13
check "--min-deployment-target 10.13 is taken" "$(has 'min-deployment-target 10.13')"
genenv OPEN_SDK_MIN_DEPLOYMENT_TARGET=10.15 -- --show-config
check "OPEN_SDK_MIN_DEPLOYMENT_TARGET is read" "$(has 'min-deployment-target 10.15')"
genenv OPEN_SDK_MIN_DEPLOYMENT_TARGET=10.15 -- --show-config --min-deployment-target=12.0
check "  and the option wins" "$(has 'min-deployment-target 12.0')"
for bad in x 11 11.0.1 11.x -1.0 "" 26.6 27.0; do
  gen --show-config --min-deployment-target "$bad"
  check "a bad --min-deployment-target '$bad' is refused (rc 2)" "$(isrc 2)"
done
gen --show-config --macos 14.3 --min-deployment-target 14.3
check "a minimum equal to the release is accepted" "$(isrc 0)"
gen --show-config --macos 14.3 --min-deployment-target 15.0
check "a minimum above the release is refused (rc 2)" "$(isrc 2)"
# the default minimum is the column min-target of data/releases.txt
for rv in "10.9 10.6" "10.15 10.6" "11.3 10.9" "12.3 10.9" "15.5 10.13" "26.0 11.0"; do
  gen --show-config --core --macos "${rv% *}"
  check "the minimum of macOS ${rv% *} is ${rv#* } by default" "$(has "min-deployment-target ${rv#* }")"
done
# a minimum below 10.9 needs the startup objects of Csu, which only the manifests of macOS 10.9 to 10.15 list
gen --show-config --core --macos 10.13 --min-deployment-target 10.5
check "a minimum below 10.9 is accepted where the manifest has Csu" "$(isrc 0)"
gen --show-config --macos 14.3 --min-deployment-target 10.8
check "a minimum below 10.9 is refused where the manifest has no Csu (rc 2)" "$(isrc 2)"
gen --show-config --macos 14.3 --min-deployment-target 10.9
check "a minimum of 10.9 needs no Csu" "$(isrc 0)"

# the commit of the generator: the label of the tarball name, "unknown" without a checkout
gl() { ( . "$HERE/../../lib/common.sh"; generator_label "$1" ); }
check "the label of a commit is its first 7 characters" "$( [ "$(gl 0123456789abcdef0123456789abcdef01234567)" = 0123456 ] && echo ok || echo no)"
check "the label unknown stays as it is" "$( [ "$(gl unknown)" = unknown ] && echo ok || echo no)"
check "the label of a modified commit is its first 7 characters and -modified" "$( [ "$(gl 0123456789abcdef0123456789abcdef01234567-modified)" = 0123456-modified ] && echo ok || echo no)"
mkdir -p "$T/nogit"
# shellcheck disable=SC2034  # SELF is read by generator_commit
gc() { ( SELF=$T/nogit; . "$HERE/../../lib/common.sh"; generator_commit ); }
check "generator_commit is unknown outside a checkout" "$( [ "$(gc)" = unknown ] && echo ok || echo no)"
if command -v git >/dev/null 2>&1; then
  mkdir -p "$T/repo"
  git -C "$T/repo" init -q && echo one > "$T/repo/f" && git -C "$T/repo" add f &&
    git -C "$T/repo" -c user.name=t -c user.email=t@example.com commit -q -m one
  # shellcheck disable=SC2034  # SELF is read by generator_commit
  gcr() { ( SELF=$T/repo; . "$HERE/../../lib/common.sh"; generator_commit ); }
  check "generator_commit is the whole commit in a clean checkout" "$( [ "$(gcr)" = "$(git -C "$T/repo" rev-parse HEAD)" ] && echo ok || echo no)"
  echo two > "$T/repo/f"
  check "generator_commit adds -modified if a tracked file is changed" "$( [ "$(gcr)" = "$(git -C "$T/repo" rev-parse HEAD)-modified" ] && echo ok || echo no)"
fi
# NOTICE_DATE: the date of the generator commit; the day of the build and a warning if it cannot be read
# shellcheck disable=SC2034  # SELF is read by set_notice_date
nd() { ( SELF=$1; . "$HERE/../../lib/common.sh"; set_notice_date "$2"; echo "$NOTICE_DATE|$NOTICE_DATE_WARNING" ); }
today=$(date -u +%Y-%m-%d)
r=$(nd "$T/nogit" unknown)
check "the notice date without a commit is the day of the build" "$( [ "${r%%|*}" = "$today" ] && echo ok || echo no)"
check "  and a warning says so" "$(case ${r#*|} in (*"date of the build"*"not reproducible"*) echo ok;; (*) echo no;; esac)"
if command -v git >/dev/null 2>&1; then
  GIT_COMMITTER_DATE='2020-02-03T12:00:00+0000' git -C "$T/repo" -c user.name=t -c user.email=t@example.com commit -q -a -m two
  r=$(nd "$T/repo" "$(git -C "$T/repo" rev-parse HEAD)")
  check "the notice date is the date of the generator commit" "$( [ "$r" = "2020-02-03|" ] && echo ok || echo no)"
  echo three > "$T/repo/f"
  r=$(nd "$T/repo" "$(git -C "$T/repo" rev-parse HEAD)-modified")
  check "  also for a modified commit, without a warning" "$( [ "$r" = "2020-02-03|" ] && echo ok || echo no)"
  r=$(nd "$T/repo" 0123456789abcdef0123456789abcdef01234567)
  check "a commit that git does not know falls back to the build day with a warning" "$( [ "${r%%|*}" = "$today" ] && [ -n "${r#*|}" ] && echo ok || echo no)"
fi
gen --help
check "--help names the commit in the tarball name" "$(has 'open-sdk-<COMMIT>.tar.xz')"

# -v, --verbose: only the build shows more; the other actions print the same
gen --show-config; plain=$out
gen -v --show-config
check "-v is accepted" "$(isrc 0)"
check "  and changes nothing of --show-config" "$( [ "$out" = "$plain" ] && echo ok || echo no)"
gen --show-config --verbose
check "--verbose is accepted" "$( [ "$rc" = 0 ] && [ "$out" = "$plain" ] && echo ok || echo no)"
gen --help
check "--help names --verbose" "$(has '-v, --verbose')"
# to_log, quiet, show_log: the output goes to the log, and with VERBOSE=1 also to stdout
# shellcheck disable=SC2034  # VERBOSE is read by the functions of common.sh
vt() { ( set -o pipefail; VERBOSE=$1; shift; . "$HERE/../../lib/common.sh"; "$@" ); }
out=$(vt 0 to_log "$T/v.log" echo logged-line); rc=$?
check "to_log without -v writes only the log" "$( [ "$rc" = 0 ] && [ -z "$out" ] && [ "$(cat "$T/v.log")" = logged-line ] && echo ok || echo no)"
out=$(vt 1 to_log "$T/v.log" echo logged-line); rc=$?
check "to_log with -v shows the output and writes the log" "$( [ "$rc" = 0 ] && [ "$out" = logged-line ] && [ "$(cat "$T/v.log")" = logged-line ] && echo ok || echo no)"
out=$(vt 1 to_log "$T/v.log" sh -c 'echo err >&2; exit 3'); rc=$?
check "  it keeps the failure of the command and its stderr" "$( [ "$rc" != 0 ] && [ "$out" = err ] && [ "$(cat "$T/v.log")" = err ] && echo ok || echo no)"
out=$(vt 0 to_log "$T/v2.log" false); rc=$?
check "  also without -v" "$( [ "$rc" != 0 ] && echo ok || echo no)"
out=$(vt 0 quiet echo count); check "quiet hides stdout without -v" "$( [ -z "$out" ] && echo ok || echo no)"
out=$(vt 1 quiet echo count); check "  and shows it with -v" "$( [ "$out" = count ] && echo ok || echo no)"
out=$(vt 0 show_log "$T/v.log"); check "show_log shows nothing without -v" "$( [ -z "$out" ] && echo ok || echo no)"
out=$(vt 1 show_log "$T/v.log"); check "  and the file with -v" "$( [ "$out" = err ] && echo ok || echo no)"

# several SDKs: --macos LIST, --release, --release-all, --release-other-platforms
gen --show-config --macos 14.3,26.5
check "--macos LIST: the config of every SDK" "$( [ "$(has 'macos 14.3')$(has 'macos 26.5')$(has '/build/14.3')$(has '/build/26.5')" = okokokok ] && echo ok || echo no)"
gen --show-config --macos all --core -w w
check "--macos all --core: a work directory <version>-core for each release" "$( [ "$(has "work $T/w/11.3-core")$(has "work $T/w/26.5-core")" = okok ] && echo ok || echo no)"
gen --show-config --macos all -w w
check "--macos all: core where there is no full SDK, else full" "$( [ "$(has "work $T/w/10.13-core")$(has "work $T/w/14.3
")" = okok ] && echo ok || echo no)"
gen --show-config --macos 26.5,26.5 -w w
check "a list of one release is a single run (work directory as before)" "$( [ "$(has "work $T/w
")" = ok ] && echo ok || echo no)"
gen --macos 14.3,10.13;              check "--macos LIST: a full SDK that does not exist is refused (rc 2)" "$(isrc 2)"
gen --macos 14.3,;                  check "--macos LIST: an empty entry is refused (rc 2)" "$(isrc 2)"
gen --macos 14.3,9.9;               check "--macos LIST: an unknown release is refused (rc 1)" "$(isrc 1)"
gen --macos all --libcxx 16.0.6;    check "--libcxx needs one release (rc 2)" "$(isrc 2)"
gen --show-config --macos 14.3,26.5 --libcxx 17.0.6 --core; check "  also with a list" "$(isrc 2)"
gen --release --macos 14.3;         check "--release refuses --macos (rc 2)" "$(isrc 2)"
gen --release --core;               check "--release refuses --core (rc 2)" "$(isrc 2)"
gen --release --show-config;        check "--release --show-config works (5 SDKs)" "$( [ "$rc" = 0 ] && [ "$(printf '%s\n' "$out" | grep -c '^macos ')" = 5 ] && echo ok || echo no)"
check "  the output goes to release/<commit>/" "$(has '/out/release/')"
gen --help;                         check "--help names --release" "$(has '--release ')"
gen --release-all --macos 14.3;     check "--release-all refuses --macos (rc 2)" "$(isrc 2)"
gen --release-all --core;           check "--release-all refuses --core (rc 2)" "$(isrc 2)"
gen --release-all --show-config;    check "--release-all --show-config works (23 SDKs)" "$( [ "$rc" = 0 ] && [ "$(printf '%s\n' "$out" | grep -c '^macos ')" = 23 ] && echo ok || echo no)"
check "  the output goes to release-all/<commit>/" "$(has '/out/release-all/')"
gen --help;                         check "--help names --release-all" "$(has '--release-all')"
check "  and --release-other-platforms" "$(has '--release-other-platforms')"
gen --release-other-platforms --macos 26.0;             check "--release-other-platforms refuses --macos (rc 2)" "$(isrc 2)"
gen --release-other-platforms --core;                   check "  --core (rc 2)" "$(isrc 2)"
gen --release-other-platforms --core --platform watchos; check "  --platform (rc 2)" "$(isrc 2)"
gen --release-other-platforms --min-deployment-target 13.0; check "  --min-deployment-target (rc 2)" "$(isrc 2)"
gen --release-other-platforms --show-config -w w
check "--release-other-platforms --show-config works" "$(isrc 0)"
check "  every SDK of the list, in its order" "$( [ "$(printf '%s\n' "$out" | awk '$1 == "platform" { print $2, $3 }')" = "$(awk '!/^#/ { print $1, $2 }' "$HERE/../../data/release-other-platforms.txt")" ] && echo ok || echo no)"
check "  a work directory for each" "$( [ "$(has "work $T/w/iphoneos-26.5")$(has "work $T/w/iphoneos-10.3")" = okok ] && echo ok || echo no)"
check "  the output goes to release-other-platforms/<commit>/" "$(has '/out/release-other-platforms/')"
gen --release-all-platforms --macos 26.0;             check "--release-all-platforms refuses --macos (rc 2)" "$(isrc 2)"
gen --release-all-platforms --core;                   check "  --core (rc 2)" "$(isrc 2)"
gen --release-all-platforms --min-deployment-target 13.0; check "  --min-deployment-target (rc 2)" "$(isrc 2)"
sdks() { printf '%s\n' "$out" | awk '$1 == "macos" || $1 == "variant" || $1 == "platform"'; }
gen --release --show-config;                  want=$(sdks)
gen --release-other-platforms --show-config;  want="$want
$(sdks)"
gen --release-all-platforms --show-config
check "--release-all-platforms: the SDKs of --release, then those of --release-other-platforms" "$( [ "$rc" = 0 ] && [ "$(sdks)" = "$want" ] && echo ok || echo no)"
check "  the output goes to release-all-platforms/<commit>/" "$(has '/out/release-all-platforms/')"
gen --help;                                   check "  --help names it" "$(has '--release-all-platforms')"

gen --show-config --platform iphoneos --core --ios-version 10.3
check "--ios-version 10.3 is taken" "$( [ "$rc" = 0 ] && [ "$(has 'iphoneos 10.3')" = ok ] && echo ok || echo no)"
gen --show-config --platform iphoneos --core --ios-version 11.0
check "another --ios-version is refused (rc 2)" "$(isrc 2)"
gen --show-config --core --ios-version 10.3
check "--ios-version needs --platform iphoneos (rc 2)" "$(isrc 2)"
gen --show-config --platform iphoneos --core --ios-version 10.3 --min-deployment-target 4.3
check "iOS 10.3 has no target below 5.0 (rc 2)" "$(isrc 2)"
gen --show-config --platform iphoneos --core --ios-version 4.2
check "--ios-version 4.2 is taken" "$( [ "$rc" = 0 ] && [ "$(has 'iphoneos 4.2')" = ok ] && echo ok || echo no)"
gen --show-config --platform iphoneos --core --ios-version 4.2 --libcxx 21.1.8
check "  without libc++: --libcxx is refused (rc 2)" "$(isrc 2)"
gen --show-config --platform iphoneos --core --ios-version 4.2 --min-deployment-target 4.0
check "iOS 4.2 has no target below 4.2 (rc 2)" "$(isrc 2)"

echo "1..$n"
exit $fail
