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

# sha256_check HASH FILE
sha256_check() { [ "$(sha256_of "$2")" = "$1" ]; }

# GNU make for the Makefiles of xnu: gmake on the BSDs, make elsewhere
# shellcheck disable=SC2209
if command -v gmake >/dev/null 2>&1; then MAKE=gmake; else MAKE=make; fi
export MAKE

die() { echo "make-open-sdk.sh: $*" >&2; exit 1; }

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
default_release() { data_lines "$DATA/releases.txt" | awk '$7 == "default" { print $1 }'; }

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
  v=$(data_lines "$DATA/library-versions.txt" |
    awk -v n="$1" -v r="$SDK_VERSION" -v c="$2" '$1 == n && index("," $2 ",", "," r ",") { print $c; exit }')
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
  python3 -I "$HELPERS/write_tbd.py" "$out" "$inst" "$cur" "$syms" --compat "$compat" --archs "$TBD_ARCHS" ${1+"$@"}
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
# lines of FILE are "SYMBOL ARCHS [RELEASES]": ARCHS is all or a comma-separated list of i386, x86_64 and
# arm64; RELEASES (optional) is a comma-separated list of releases of data/releases.txt, each with a leading
# ! for "all but this release"; the line is for the release being built if it is named, or (only !) not
# excluded (data/symbols/compiler-rt.txt, libunwind.txt); a release that data/releases.txt does not have is an error
syms_by_arch() {
  local a known
  known=$(releases | tr '\n' ,)
  for a in $TBD_ARCHS; do
    data_lines "$1" | awk -v a="$a" -v rel="$SDK_VERSION" -v file="$1" -v known=",$known" '
      { n = split($2, list, ",")
        good = (NF == 2 || NF == 3)
        for (i = 1; i <= n; i++) if (!(list[i] == "all" && n == 1) && list[i] != "i386" && list[i] != "x86_64" && list[i] != "arm64") good = 0
        if (NF == 3) {
          m = split($3, rl, ",")
          for (i = 1; i <= m; i++) { r = rl[i]; sub(/^!/, "", r); if (!index(known, "," r ",")) good = 0 }
        }
        if (!good) { print "make-open-sdk.sh: " file ": bad line: " $0 > "/dev/stderr"; bad = 1; next }
        hit = ($2 == "all")
        for (i = 1; i <= n; i++) if (list[i] == a) hit = 1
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
  python3 -I "$HELPERS/header_syms.py" --flags="$flags" --archs="$TBD_ARCHS" --macos="$SDK_VERSION" \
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

  # 3. llvm-nm, next to clang or in the PATH, for the libc++ symbols of i386
  # (helpers/cxx_i386_syms.py; the SDKs of macOS 10.9 to 10.13)
  case " $TBD_ARCHS " in
    *" i386 "*)
      if has_step cxx && ! { t=$(command -v "$CLANG") && [ -x "$(dirname "$t")/llvm-nm" ]; } &&
         ! command -v llvm-nm >/dev/null 2>&1; then
        die "llvm-nm is needed for the libc++ symbols of i386 (macOS $SDK_VERSION): it must be next to $CLANG or in the PATH"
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
  CLANG="$CLANG_PATH" "$@"; }

# plain_env COMMAND...: run COMMAND in a clean environment with only the
# system's tools in the PATH (no host tools, no variables)
plain_env() { env -i PATH="/usr/bin:/bin:/usr/sbin$AENV_PATH" "$@"; }
