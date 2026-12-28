#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Common helpers: logging, portability wrappers, tool checks.
# Sourced by make-open-sdk.sh; not meant to be run on its own.

# log TEXT...: a heading of the output.  After the first one, the first heading
# of a step is preceded by an empty line (LOG_GAP=1 is set by the loop over the steps).
LOG_PRINTED=0 LOG_GAP=0
log() {
  if [ "$LOG_GAP" = 1 ] && [ "$LOG_PRINTED" = 1 ]; then echo >&2; fi
  LOG_GAP=0 LOG_PRINTED=1
  printf '== %s\n' "$*" >&2
}

# ---------------------------------------------------------------------------
# Portability helpers: the script runs on Linux, macOS (bash 3.2, BSD tools),
# FreeBSD and OpenBSD.  No GNU-only options (sed -i, head -n -N, cp -a,
# sha256sum, tar --sort, ...) and no bash 4 features below.
# ---------------------------------------------------------------------------
# sed_inplace FILE SED-ARGS...: like GNU `sed -i`; BSD sed needs a suffix
# argument for -i, and the two flavours disagree on what it means.
sed_inplace() {
  local f=$1 t; shift
  t=$f.open-sdk-sed.$$
  sed "$@" "$f" > "$t" && cat "$t" > "$f"
  rm -f "$t"
}

# perl_first_include FILE TEXT: put TEXT (with \n for new lines) in front of
# the first #include line of FILE (what GNU sed does with 0,/^#include/s//.../)
perl_first_include() {
  INSERT_TEXT=$2 perl -pi -e 'BEGIN { ($t = $ENV{INSERT_TEXT}) =~ s/\\n/\n/g } if (!$d && s/^#include/${t}#include/) { $d = 1 }' "$1"
}

# copy_tree FROM TO: copy the contents of the directory FROM into TO, keeping
# symlinks and modes (cp -a is not available on OpenBSD)
copy_tree() { cp -RPp "$1/." "$2/"; }

# copy_optional FILE DIR: copy FILE into DIR if the sources have it (a file that
# only the projects of some releases have)
copy_optional() { [ ! -f "$1" ] || cp "$1" "$2"; }

# existing_paths DIR PATH...: the PATHs (relative to DIR) that DIR has, separated by spaces (a list of
# headers of the newest release, cut down to those that the project of an older release has)
existing_paths() {
  local d=$1 p r=; shift
  for p in "$@"; do [ ! -e "$d/$p" ] || r="$r${r:+ }$p"; done
  echo "$r"
}

# sha256_of FILE: the SHA-256 of FILE (hex)
sha256_of() {
  if command -v sha256sum >/dev/null 2>&1; then sha256sum "$1" | cut -d' ' -f1
  elif command -v shasum >/dev/null 2>&1; then shasum -a 256 "$1" | cut -d' ' -f1
  elif command -v sha256 >/dev/null 2>&1; then sha256 -q "$1"
  else openssl dgst -sha256 "$1" | sed 's/.*= *//'; fi
}

# sha256_digest FILE: sha256_of FILE, status 1 if that fails or prints no SHA-256
sha256_digest() {
  local h
  h=$(sha256_of "$1") || return 1
  case $h in *[!0-9a-f]*) return 1;; esac
  [ "${#h}" = 64 ] || return 1
  echo "$h"
}

# sha256_check HASH FILE
sha256_check() { [ "$(sha256_of "$2")" = "$1" ]; }

# GNU make for the Makefiles of xnu: gmake on the BSDs, make elsewhere
# shellcheck disable=SC2209
if command -v gmake >/dev/null 2>&1; then MAKE=gmake; else MAKE=make; fi
export MAKE

die() { echo "make-open-sdk.sh: $*" >&2; exit 1; }

# cpu_count: the processes that a build may use (helpers/parallel.py: OPEN_SDK_CPUS, else the CPUs
# that this process may run on)
cpu_count() {
  python3 -I -c 'import sys; sys.path.insert(0, sys.argv[1]); import parallel; print(parallel.cpus())' "$HELPERS"
}

# The mark of the stage ($STAGE/.open-sdk-stage, not copied into the SDK):
# lines "KEY VALUE" that say what the stage was made for.  A partial build
# (-s) that uses an existing stage checks them, so that it does not pack
# the stage of another release, variant or libc++ under the name of this one.
stage_mark_file() { echo "$STAGE/.open-sdk-stage"; }

# stage_mark_set KEY VALUE: set one line of the mark (the other lines stay)
stage_mark_set() {
  local f t; f=$(stage_mark_file); t=$f.new
  { [ ! -f "$f" ] || grep -v "^$1 " "$f" || true; echo "$1 $2"; } > "$t"   # (|| true: no other line is no error)
  mv "$t" "$f"
}

# stage_mark_check KEY=VALUE...: die if the mark of the stage is missing or
# differs in one of the keys
stage_mark_check() {
  local f kv k v have; f=$(stage_mark_file)
  [ -f "$f" ] || die "the staging $STAGE has no mark: it was not made by this version of the script; run the steps from headers on (e.g. without -s) to make it again"
  for kv in "$@"; do
    k=${kv%%=*}; v=${kv#*=}
    have=$(sed -n "s/^$k //p" "$f")
    [ "$have" = "$v" ] || die "the staging $STAGE was made for $k ${have:-(unset)}, not for $k $v; run the steps from headers on (e.g. without -s) to make it again, or use the work directory of that build"
  done
}

# version_lt A B: is the version A (MAJOR.MINOR[.PATCH]) lower than B?
version_lt() {
  awk -v a="$1" -v b="$2" 'BEGIN {
    split(a, x, "."); split(b, y, ".")
    for (i = 1; i <= 3; i++) if (x[i] + 0 != y[i] + 0) exit !(x[i] + 0 < y[i] + 0)
    exit 1 }'
}

# require_lines FILE MIN MESSAGE: stop with MESSAGE if FILE has fewer than MIN
# lines (a list of symbols that a scan made: too few means the scan failed)
require_lines() {
  [ "$(wc -l < "$1")" -ge "$2" ] || die "$3"
}

# to_log LOG COMMAND...: run COMMAND with its output (stdout and stderr) in
# LOG.  With -v (VERBOSE=1) the output is shown too, and so it is in build.log;
# the status is the one of COMMAND (pipefail).
to_log() {
  local log=$1; shift
  if [ "${VERBOSE:-0}" = 1 ]; then "$@" 2>&1 | tee "$log"; else "$@" > "$log" 2>&1; fi
}

# quiet COMMAND...: run COMMAND without its standard output (a count of files
# or symbols that the steps do not show); with -v it is shown.
quiet() {
  if [ "${VERBOSE:-0}" = 1 ]; then "$@"; else "$@" > /dev/null; fi
}

# show_log FILE: with -v, show a log that a helper wrote (the errors of clang
# that libsystem_syms.py expects)
show_log() {
  if [ "${VERBOSE:-0}" = 1 ]; then cat "$1"; fi
}

# run_logged LOG COMMAND...: run a command of Apple's scripts with its output
# in LOG; if it fails, show the end of the log and stop.
run_logged() {
  local log=$1; shift
  to_log "$log" "$@" || { tail -n 30 "$log" >&2; die "failed: $* (the log is $log)"; }
}

# product_build_version PLATFORM RELEASE: ProductBuildVersion of SystemVersion.plist: BUILD_VERSION (from
# OPEN_SDK_BUILD_VERSION), else the build of RELEASE in data/releases.txt ("-": none) for macOS and in
# data/platform-builds.txt for the other platforms.  The simulators and the SDKs of --ios-version get an empty one (chosen)
product_build_version() {
  local b=${BUILD_VERSION:-}
  if [ -z "$b" ] && [ "$1" = macosx ]; then
    b=$(release_value "$2" 4)
    [ "$b" != - ] || b=
  elif [ -z "$b" ] && [ -z "${IOS_VERSION:-}" ]; then
    b=$(data_lines "$DATA/platform-builds.txt" | awk -v p="$1" -v r="$2" '$1 == p && $2 == r { print $3 }')
  fi
  echo "$b"
}

# set_platform PLATFORM: the variables of the platform (macosx, iphoneos or iphonesimulator).  iOS is
# experimental: only the core SDK, and only for the releases whose iOS version is the macOS version (26.x; the pairs
# are in data/availability-extra.dsl, the DSL of AvailabilityVersions ends before them).  Everything below that no public source gives is chosen
# (docs/SOURCES.md, "iPhoneOS and iPhoneSimulator").
#   PLAT_SDK_NAME   the prefix of the SDK directory (MacOSX, iPhoneOS, iPhoneSimulator)
#   PLAT_XNU        the platform name of xnu (XNU_PLATFORM_<name> of its headers, PLATFORM of its Makefiles)
#   PLAT_APPLE      PLATFORM_NAME of Apple's header scripts (xros: iphoneos, chosen: Libc's Platforms/ has no xros)
#   PLAT_MAP        the directory of xnu's libsyscall/Platforms for the syscall.map files
#   PLAT_TBD_OS     the OS of the targets of a .tbd (arm64-ios, arm64-ios-simulator)
#   PLAT_ARCHS      the architectures of the SDK: the standard ones of swift-build (docs/SOURCES.md)
#   PLAT_MIN_TARGET the lowest deployment target of an iOS SDK (chosen)
# shellcheck disable=SC2034  # the variables are read by the steps
set_platform() {
  PLAT_SDK_NAME=MacOSX PLAT_XNU=MacOSX PLAT_APPLE=macosx PLAT_MAP=MacOSX PLAT_TBD_OS=macos PLAT_ARCHS="" PLAT_MIN_TARGET=""
  case $1 in
    macosx) ;;
    iphoneos) PLAT_SDK_NAME=iPhoneOS PLAT_XNU=iPhoneOS PLAT_APPLE=iphoneos PLAT_TBD_OS=ios PLAT_ARCHS=arm64 PLAT_MIN_TARGET=13.0;;
    iphonesimulator) PLAT_SDK_NAME=iPhoneSimulator PLAT_XNU=iPhoneSimulator PLAT_APPLE=iphonesimulator PLAT_TBD_OS=ios-simulator PLAT_ARCHS="x86_64 arm64" PLAT_MIN_TARGET=13.0;;
    # tvOS: as iOS; TARGET_OS_IPHONE without TARGET_OS_IOS (TargetConditionals.h)
    appletvos) PLAT_SDK_NAME=AppleTVOS PLAT_XNU=AppleTVOS PLAT_APPLE=appletvos PLAT_TBD_OS=tvos PLAT_ARCHS=arm64 PLAT_MIN_TARGET=13.0;;
    appletvsimulator) PLAT_SDK_NAME=AppleTVSimulator PLAT_XNU=AppleTVSimulator PLAT_APPLE=appletvsimulator PLAT_TBD_OS=tvos-simulator PLAT_ARCHS="x86_64 arm64" PLAT_MIN_TARGET=13.0;;
    # watchOS and xrOS (visionOS): experimental like iOS.  The architectures and the lowest targets are chosen
    # (docs/SOURCES.md); arm64_32 is the ILP32 ABI of the watch (Clang: arm64_32-apple-watchos); arm64 is for watchOS
    # 26.0 and later (Clang raises an arm64 target to it); armv7k is for targets below watchOS 9.
    # watchOSDevice.xcspec of swift-build's release/6.4.x rejects armv7k (DeprecatedError), so by a rule of the
    # generator SDKs of 27 and later must not have it
    watchos) PLAT_SDK_NAME=WatchOS PLAT_XNU=WatchOS PLAT_APPLE=watchos PLAT_TBD_OS=watchos PLAT_ARCHS="arm64_32 arm64 armv7k" PLAT_MIN_TARGET=7.0;;
    watchsimulator) PLAT_SDK_NAME=WatchSimulator PLAT_XNU=WatchSimulator PLAT_APPLE=watchsimulator PLAT_TBD_OS=watchos-simulator PLAT_ARCHS="x86_64 arm64" PLAT_MIN_TARGET=7.0;;
    xros) PLAT_SDK_NAME=XROS PLAT_XNU=XROS PLAT_APPLE=iphoneos PLAT_TBD_OS=xros PLAT_ARCHS=arm64 PLAT_MIN_TARGET=1.0;;
    xrsimulator) PLAT_SDK_NAME=XRSimulator PLAT_XNU=XRSimulator PLAT_APPLE=iphonesimulator PLAT_TBD_OS=xros-simulator PLAT_ARCHS="arm64 x86_64" PLAT_MIN_TARGET=1.0;;
    *) echo "make-open-sdk.sh: --platform expects macosx, iphoneos, iphonesimulator, appletvos, appletvsimulator, watchos, watchsimulator, xros or xrsimulator, not '$1'" >&2; exit 2;;
  esac
  # PLAT_MAP: the directory of xnu's libsyscall/Platforms with the syscall.map files (MAP_PLATFORM of
  # Libsyscall.xcodeproj: watchos and iphoneos are iPhoneOS; xros is not listed there: iPhoneOS, chosen; the
  # simulators run on macOS: MacOSX, chosen)
  case $1 in iphoneos|appletvos|watchos|xros) PLAT_MAP=iPhoneOS;; esac
  PLAT_VERSION=
  if [ -n "${IOS_VERSION:-}" ]; then
    [ "$1" = iphoneos ] || { echo "make-open-sdk.sh: --ios-version needs --platform iphoneos" >&2; exit 2; }
    # (10.3: the last iOS 10 of AvailabilityVersions; Clang allows at most iOS 10 for 32-bit targets.
    # LLVM defaults arm64 to iOS 7.0: Triple.cpp, getiOSVersion)
    case $IOS_VERSION in
      10.3) PLAT_VERSION=10.3 PLAT_ARCHS="armv7 armv7s arm64" PLAT_MIN_TARGET=5.0;;
      # (4.2: libstdcxx-53.4 has the export lists of both architectures)
      4.2) PLAT_VERSION=4.2 PLAT_ARCHS="armv6 armv7" PLAT_MIN_TARGET=4.2;;
      *) echo "make-open-sdk.sh: --ios-version expects 10.3 or 4.2, not '$IOS_VERSION'" >&2; exit 2;;
    esac
  fi
  [ "$1" = macosx ] && return 0
  [ "$VARIANT" = core ] || { echo "make-open-sdk.sh: --platform $1 needs --core (experimental)" >&2; exit 2; }
  case $SDK_VERSION in
    26.*) ;;
    *) echo "make-open-sdk.sh: --platform $1 is only made for --macos 26.x (its iOS version is the same), not $SDK_VERSION" >&2; exit 2;;
  esac
  return 0
}

# has_libcxx: does the SDK have libc++?  iOS has it from 5.0 on (Clang, Darwin.cpp); the SDK of iOS 4.2 has libstdc++.
has_libcxx() { [ "${IOS_VERSION:-}" != 4.2 ]; }

# plat_target ARCH VERSION: the clang target of ARCH for the platform at the deployment target VERSION
plat_target() {
  case ${PLATFORM:-macosx} in
    macosx) echo "$1-apple-macosx$2";;
    iphoneos) echo "$1-apple-ios$2";;
    appletvos) echo "$1-apple-tvos$2";;
    appletvsimulator) echo "$1-apple-tvos$2-simulator";;
    watchos) echo "$1-apple-watchos$2";;
    watchsimulator) echo "$1-apple-watchos$2-simulator";;
    xros) echo "$1-apple-xros$2";;
    xrsimulator) echo "$1-apple-xros$2-simulator";;
    *) echo "$1-apple-ios$2-simulator";;
  esac
}

# generator_commit: the commit of this repository if it is a git checkout
# without changes to tracked files; the commit and "-modified" if there are
# changes, "unknown" if this is not a checkout (a copy, an export of git archive).  Only the
# repository at the script's own directory counts, never an enclosing one.
generator_commit() {
  [ -e "$SELF/.git" ] && command -v git >/dev/null 2>&1 || { echo unknown; return; }
  local c
  c=$(git -C "$SELF" rev-parse HEAD 2>/dev/null) || { echo unknown; return; }
  if [ -n "$(git -C "$SELF" status --porcelain --untracked-files=no 2>/dev/null)" ]; then echo "$c-modified"; else echo "$c"; fi
}

# generator_label COMMIT: what the tarball's name and the "Generator" line show:
# the first 7 characters of a commit (with "-modified" if it has that), or "unknown"
generator_label() {
  case $1 in
    unknown) echo unknown;;
    *-modified) echo "$(echo "$1" | cut -c1-7)-modified";;
    *) echo "$1" | cut -c1-7;;
  esac
}

# ---------------------------------------------------------------------------
# Readers of the files of data/ ("#" starts a comment, empty lines are
# skipped; helpers/data_files.py has the same readers for Python)
# ---------------------------------------------------------------------------
# data_lines FILE: the lines of FILE without comments and empty lines
data_lines() { sed 's/#.*//' "$1" | awk 'NF'; }

# symbol_list FILE: the symbols of a symbol list or export list, one per line
symbol_list() { data_lines "$1" | awk '{ print $1 }'; }

# release_symbols FILE COLUMN: the symbols (column 1) of the lines of FILE whose column COLUMN, the
# macOS release that brought the symbol ("-": none known, always), is not after the release
# SDK_VERSION.  A release counts with its point releases (the manifests have the tags of the newest
# one), so only MAJOR.MINOR are compared, as helpers/clang_scan.py does (release_key).  A line needs a
# field after COLUMN (the source); a short line or another value in COLUMN is an error.
release_symbols() {
  data_lines "$1" | awk -v v="$SDK_VERSION" -v c="$2" -v file="$1" '
    function lower(a, b,   x, y, i) {
      split(a, x, "."); split(b, y, ".")
      for (i = 1; i <= 2; i++) if (x[i] + 0 != y[i] + 0) return x[i] + 0 < y[i] + 0
      return 0 }
    NF <= c || $c !~ /^(-|[0-9]+(\.[0-9]+)*)$/ { print "make-open-sdk.sh: " file ": bad line: " $0 > "/dev/stderr"; bad = 1; next }
    $c == "-" || !lower(v, $c) { print $1 }
    END { exit bad }'
}

# doc_symbols FILE: the symbols of a list of tools/doc_symbols.py (data/symbols/doc/)
# that came with macOS SDK_VERSION or earlier (column 3; "-": no release known, always)
doc_symbols() { release_symbols "$1" 3; }

# data/releases.txt: release_value RELEASE COLUMN (2: the default libc++,
# 3: the variants, 4: ProductBuildVersion, 5: the lowest deployment target, 6: the
# architectures, comma-separated); releases [VARIANT]: the releases in
# the order of the file (only those with VARIANT); default_release: the
# release that is built without --macos
release_value() { data_lines "$DATA/releases.txt" | awk -v r="$1" -v c="$2" '$1 == r { print $c }'; }
releases() { data_lines "$DATA/releases.txt" | awk -v v="${1:-}" 'v == "" || index("," $3 ",", "," v ",") { print $1 }'; }
default_release() { data_lines "$DATA/releases.txt" | awk '$8 == "default" { print $1 }'; }

# data/own-files.txt: install_own_files VARIANT copies the files of VARIANT
# (all or full) that are "copied" from data/headers/<path> to the stage;
# install_own_file PATH copies one file (a "fallback")
install_own_file() {
  mkdir -p "$(dirname "$STAGE/$1")"
  cp "$DATA/headers/$1" "$STAGE/$1"
}
install_own_files() {
  local p
  for p in $(data_lines "$DATA/own-files.txt" | awk -v v="$1" '$2 == v && $3 == "copied" { print $1 }'); do
    install_own_file "$p"
  done
}

# data/libraries.txt: install name, current and compatibility version of the
# stub libraries; data/library-versions.txt: the versions of a release whose project sets
# others.  lib_field NAME COLUMN (of data/libraries.txt), lib_version NAME COLUMN (3: current,
# 4: compatibility; of the release SDK_VERSION), lib_current NAME, lib_compat NAME.
lib_field() { data_lines "$DATA/libraries.txt" | awk -v n="$1" -v c="$2" '$1 == n { print $c }'; }
lib_version() {
  local v
  # (column 3 and 4 of data/libraries.txt are column 3 and 4 of data/library-versions.txt)
  # (--ios-version: the lines of "ios<version>")
  local r=${IOS_VERSION:+ios$IOS_VERSION}
  v=$(data_lines "$DATA/library-versions.txt" |
    awk -v n="$1" -v r="${r:-$SDK_VERSION}" -v c="$2" '$1 == n && index("," $2 ",", "," r ",") { print $c; exit }')
  [ -n "$v" ] || v=$(lib_field "$1" "$2")
  echo "$v"
}
lib_compat() { lib_version "$1" 4; }

# tag_version PROJECT: the number of the tag of PROJECT in the manifest
# ("libffi-40" gives 40), at most three components, and only those that the version of a
# Mach-O library holds (X.Y.Z with Y and Z up to 255): the first component above 255 after
# the first one ends it ("Security-58286.270.3.0.1" gives 58286)
tag_version() {
  local t
  t=$(echo "$PROJECTS" | awk -v p="$1" '$1 == p { print $2 }')
  [ -n "$t" ] || die "the manifest of macOS $SDK_VERSION has no project $1"
  echo "${t#"$1"-}" | awk -F. '{ v = $1; for (i = 2; i <= 3 && i <= NF && $i + 0 <= 255; i++) v = v "." $i; print v }'
}

# in_manifest PROJECT: succeeds if the manifest of macOS SDK_VERSION has PROJECT.  The sources in SRC are shared by
# the releases, so the sources of a project of another release can be there.
in_manifest() {
  echo "$PROJECTS" | awk -v p="$1" '$1 == p { f = 1 } END { exit !f }'
}

lib_current() {
  local v
  v=$(lib_version "$1" 3)
  case $v in tag:*) tag_version "${v#tag:}";; *) echo "$v";; esac
}

# mk_lib_tbd NAME OUTFILE SYMFILE [MK_TBD-OPTION...]: the .tbd of a library of
# data/libraries.txt, for the architectures TBD_ARCHS
mk_lib_tbd() {
  local name=$1 out=$2 syms=$3 inst cur compat; shift 3
  inst=$(lib_field "$name" 2); cur=$(lib_current "$name"); compat=$(lib_compat "$name")
  [ -n "$inst" ] && [ -n "$cur" ] && [ -n "$compat" ] || die "data/libraries.txt has no complete line for $name"
  python3 -I "$HELPERS/write_tbd.py" "$out" "$inst" "$cur" "$syms" --compat "$compat" --archs "$TBD_ARCHS" --os "${PLAT_TBD_OS:-macos}" \
    ${IOS_VERSION:+--no-arm64e} ${1+"$@"}   # (arm64e came with iOS 14: LLVM, Triple.cpp, getMinimumSupportedOSVersion)
}

# set_notice_date COMMIT: NOTICE_DATE, the date in the notices of changed headers
# (helpers/notice.py): "changed by the generator as of DATE".  It is the date of
# the generator commit (COMMIT of generator_commit, with or without "-modified";
# the date that git shows for it, YYYY-MM-DD), so that two builds of the same
# commit give the same headers.  If the commit cannot be read, it is the day of the
# build (UTC) and NOTICE_DATE_WARNING says what that means; else the warning is empty.
NOTICE_DATE=
NOTICE_DATE_WARNING=
# shellcheck disable=SC2034  # NOTICE_DATE_WARNING is read by make-open-sdk.sh
set_notice_date() {
  local d=
  case $1 in
    unknown) ;;
    *) d=$(git -C "$SELF" log -1 --format=%cd --date=short "${1%-modified}" 2>/dev/null) || d=;;
  esac
  case $d in
    [0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]) NOTICE_DATE=$d; NOTICE_DATE_WARNING=;;
    *)
      NOTICE_DATE=$(date -u +%Y-%m-%d)
      NOTICE_DATE_WARNING="the date of the generator commit cannot be read: the notices in the changed headers carry the date of the build ($NOTICE_DATE), and the SDK is not reproducible (two builds on different days differ)";;
  esac
}

# add_notice FILE TEXT: the notice that a header was changed by this script
# (helpers/notice.py), dated by NOTICE_DATE.
add_notice() { python3 -I "$HELPERS/notice.py" "$NOTICE_DATE" "$1" "$2"; }

# run_unifdef ARGS...: the unifdef of the step host.  Its status 1 means that
# it changed the file, not an error (2 is one).
run_unifdef() { "$HOST/bin/unifdef" "$@" || [ $? -eq 1 ]; }

# TBD_ARCHS: the architectures of the symbol lists ("ARCH SYMBOL" lines) that
# helpers/write_tbd.py reads (it writes arm64e and x86_64h from them)
TBD_ARCHS=${TBD_ARCHS:-x86_64 arm64}   # (make-open-sdk.sh sets it from data/releases.txt)

# syms_for_archs FILE: the symbols of FILE (symbol_list) as "ARCH SYMBOL"
# lines for TBD_ARCHS
syms_for_archs() {
  local a
  for a in $TBD_ARCHS; do symbol_list "$1" | awk -v a="$a" '{ print a " " $0 }'; done
}

# syms_by_arch FILE: the symbols of FILE as "ARCH SYMBOL" lines for TBD_ARCHS.  The
# lines of FILE are "SYMBOL ARCHS [RELEASES]": ARCHS is all or a comma-separated list of i386, x86_64,
# arm64, armv6, armv7, armv7s and armv7k; RELEASES (optional) is a comma-separated list of releases of data/releases.txt, each with a leading
# ! for "all but this release"; the line is for the release being built if it is named, or (only !) not
# excluded (data/symbols/compiler-rt.txt, libunwind.txt); a release that data/releases.txt does not have is an error
syms_by_arch() {
  local a known
  known=$(releases | tr '\n' ,)
  for a in $TBD_ARCHS; do
    # (arm64_32 takes the lines of arm64: the same CPU, the same lists)
    data_lines "$1" | awk -v a="$a" -v ma="${a/arm64_32/arm64}" -v rel="$SDK_VERSION" -v file="$1" -v known=",$known" '
      { n = split($2, list, ",")
        good = (NF == 2 || NF == 3)
        for (i = 1; i <= n; i++) if (!(list[i] == "all" && n == 1) && index(" i386 x86_64 arm64 armv6 armv7 armv7s armv7k ", " " list[i] " ") == 0) good = 0
        if (NF == 3) {
          m = split($3, rl, ",")
          for (i = 1; i <= m; i++) { r = rl[i]; sub(/^!/, "", r); if (!index(known, "," r ",")) good = 0 }
        }
        if (!good) { print "make-open-sdk.sh: " file ": bad line: " $0 > "/dev/stderr"; bad = 1; next }
        hit = ($2 == "all")
        for (i = 1; i <= n; i++) if (list[i] == ma) hit = 1
        if (NF == 3) {
          m = split($3, rl, ","); named = 0; found = 0; excluded = 0
          for (i = 1; i <= m; i++) {
            r = rl[i]
            if (substr(r, 1, 1) == "!") { if (substr(r, 2) == rel) excluded = 1 }
            else { named = 1; if (r == rel) found = 1 }
          }
          if (excluded || (named && !found)) hit = 0
        }
        if (hit) print a " " $1 }
      END { exit bad }' || die "$1 has a line that is not \"SYMBOL ARCHS [RELEASES]\""
  done
}

# header_syms OUT CLANG-FLAGS [--keep=PATHS] HEADER...: the symbols that the HEADERs of the stage
# declare for TBD_ARCHS, as "ARCH SYMBOL" lines, without those that are newer than the release
# (helpers/header_syms.py)
header_syms() {
  local out=$1 flags=$2; shift 2
  python3 -I "$HELPERS/header_syms.py" --flags="$flags" --archs="$TBD_ARCHS" --macos="${PLAT_VERSION:-$SDK_VERSION}" --os="${PLAT_TBD_OS:-macos}" \
    "$STAGE" "$CLANG_PATH" "$out" "$@"
}

# has_step NAME: is the step in the list of steps to run?
has_step() { case " $STEPS " in *" $1 "*) return 0;; *) return 1;; esac; }

# find_yacc: set YACC (the program) and YACC_FLAGS to a yacc that works.
# OPEN_SDK_YACC, if set, is the only candidate (a program and its flags, for
# example "bison -y").  Otherwise the first working one of yacc, bison -y and the
# places where MacPorts and Homebrew put bison.  yacc can exist and still fail:
# the command line tools of macOS have a yacc that wants Xcode's bison.
find_yacc() {
  local c cmd flags t=$WORK/yacc-test cands
  if [ -n "${OPEN_SDK_YACC:-}" ]; then cands=$OPEN_SDK_YACC
  else
    cands="yacc
bison -y
/opt/local/bin/bison -y
/opt/homebrew/opt/bison/bin/bison -y
/usr/local/opt/bison/bin/bison -y"
  fi
  rm -rf "$t"; mkdir -p "$t"
  printf '%%%%\ns: ;\n' > "$t/t.y"
  YACC=
  # shellcheck disable=SC2034
  while IFS= read -r c; do
    [ -n "$c" ] || continue
    cmd=${c%% *}; flags=
    [ "$cmd" = "$c" ] || flags=${c#* }
    command -v "$cmd" >/dev/null 2>&1 || continue
    if (cd "$t" && "$cmd" $flags -d t.y) >/dev/null 2>&1; then
      YACC=$(command -v "$cmd"); YACC_FLAGS=$flags
      break
    fi
  done <<EOF2
$cands
EOF2
  rm -rf "$t"
  [ -n "$YACC" ]
}

# BASE_TOOLS: the tools that every run needs, whatever the steps.
BASE_TOOLS="python3 perl sed awk cut tr sort find"

# tools_of_step STEP: the tools that STEP needs besides BASE_TOOLS.
tools_of_step() {
  case $1 in
    fetch)                echo git; [ "$VARIANT" = core ] || echo curl;;
    host)                 echo "$CLANG" flex;;
    headers)              echo "$MAKE" "$CLANG";;
    stubs|cxx|frameworks) echo "$CLANG";;
    libs)                 echo "$CLANG" curl;;
    tarball)              echo tar;;
    swift)                echo bsdtar "$CLANG";;
  esac
}

# Fail early, with all missing tools at once.  Only the tools of the steps
# that run are needed.
check_tools() {
  local t s missing=""

  # 1. Every tool of every step that runs must be in the PATH.
  for t in $BASE_TOOLS $(for s in $STEPS; do tools_of_step "$s"; done); do
    command -v "$t" >/dev/null 2>&1 || case " $missing " in *" $t "*) ;; *) missing="$missing $t";; esac
  done
  # xz: the xz tool, or bsdtar with liblzma (macOS has no xz)
  if has_step tarball; then
    command -v xz >/dev/null 2>&1 || command -v bsdtar >/dev/null 2>&1 || missing="$missing xz(or bsdtar)"
  fi
  if [ -n "$missing" ]; then
    echo "make-open-sdk.sh: missing tools:$missing" >&2
    echo "Needed: git curl python3 perl flex yacc (or bison), GNU make, clang, tar, xz or bsdtar." >&2
    exit 1
  fi

  # 2. Versions and variants.
  python3 -I -c 'import sys; sys.exit(sys.version_info < (3, 7))' 2>/dev/null ||
    die "Python 3.7 or newer is needed ($(python3 -V 2>&1))"
  if has_step headers && ! "$MAKE" --version 2>/dev/null | grep GNU > /dev/null; then
    die "GNU make is needed for the Makefiles of xnu (BSD: pkg/pkg_add gmake)"
  fi

  # 3. llvm-nm, next to clang or in the PATH, for the libc++ symbols of i386, arm64_32 and 32-bit ARM
  # (helpers/cxx_derived_syms.py; the SDKs of macOS 10.9 to 10.13)
  case " $TBD_ARCHS " in
    *" i386 "*|*" arm64_32 "*|*" armv6 "*|*" armv7 "*|*" armv7k "*)
      if has_step cxx && ! { t=$(command -v "$CLANG") && [ -x "$(dirname "$t")/llvm-nm" ]; } &&
         ! command -v llvm-nm >/dev/null 2>&1; then
        die "llvm-nm is needed for the libc++ symbols of i386, arm64_32 and 32-bit ARM (${PLATFORM:-macosx} ${PLAT_VERSION:-$SDK_VERSION}): it must be next to $CLANG or in the PATH"
      fi;;
  esac

  # 4. yacc, only if migcom has to be built.
  if has_step host && [ ! -x "$HOST/bin/migcom" ]; then
    if ! find_yacc; then
      if [ -n "${OPEN_SDK_YACC:-}" ]; then die "OPEN_SDK_YACC='$OPEN_SDK_YACC' does not work"; fi
      die "no working yacc: macOS command line tools have a yacc that needs Xcode. Install bison (MacPorts: /opt/local/bin/bison, Homebrew: /opt/homebrew/opt/bison/bin/bison or /usr/local/opt/bison/bin/bison) or set OPEN_SDK_YACC"
    fi
  fi
}

# clean_work build|all: delete the build files (build: keep src/, the clones)
# or the whole work directory.  Only a directory that this script made.
clean_work() {
  [ -e "$WORK" ] || { log "nothing to clean: $WORK does not exist"; return 0; }
  [ -f "$WORK/.open-sdk-work" ] || die "$WORK is not a work directory of this script (no .open-sdk-work), not deleting it"
  if [ "$1" = all ]; then
    log "delete $WORK"
    rm -rf "${WORK:?}"
  else
    log "delete the build files in $WORK (src/ stays)"
    find "${WORK:?}" -mindepth 1 -maxdepth 1 ! -name src ! -name .open-sdk-work -exec rm -rf {} +
  fi
}

# ---------------------------------------------------------------------------
# Apple's build scripts
# ---------------------------------------------------------------------------
# aenv COMMAND...: run COMMAND (a script of Apple's) in a clean environment
# with the host tools first in the PATH.
# (The scripts start `bash`: on the BSDs it is in /usr/local/bin, so the
# directory of the running bash is added to the PATH if it is not a standard one.)
case $(dirname "$BASH") in /usr/bin|/bin|/usr/sbin) AENV_PATH=;; *) AENV_PATH=:$(dirname "$BASH");; esac
aenv() { env -i HOME="$HOME" PATH="$HOST/bin:/usr/bin:/bin:/usr/sbin$AENV_PATH" TERM=dumb \
  ${TMPDIR:+"TMPDIR=$TMPDIR"} CLANG="$CLANG_PATH" "$@"; }

# plain_env COMMAND...: run COMMAND in a clean environment with only the
# system's tools in the PATH (no host tools, no variables)
plain_env() { env -i PATH="/usr/bin:/bin:/usr/sbin$AENV_PATH" ${TMPDIR:+"TMPDIR=$TMPDIR"} "$@"; }
