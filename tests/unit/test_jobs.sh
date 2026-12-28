#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Tests of --jobs (run_multi of lib/multi.sh) with a stub instead of the builds:
# tests/unit/test_jobs.sh
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$HERE/../.." && pwd)
T=$(mktemp -d "${TMPDIR:-/tmp}/open-sdk-test.XXXXXX") || exit 2
T=$(cd "$T" && pwd -P) || exit 2
trap 'rm -rf "$T"' EXIT
fail=0 n=0

check() { # description, ok or no
  n=$((n + 1))
  if [ "$2" = ok ]; then echo "ok $n - $1"; else echo "not ok $n - $1"; echo "   rc=$rc err:"; sed 's/^/   /' "$T/err"; fail=1; fi
}
is() { [ "$1" = "$2" ] && echo ok || { echo "   got '$1', want '$2'" >&2; echo no; }; }

# The stub of make-open-sdk.sh that run_multi runs.  It records how many runs are
# there at the same time and writes what a run writes: build.log, the tree hash
# line and a tarball.  STUB_FAIL names the SDK that fails, STUB_EARLY the one
# that stops before its build starts, STUB_HANG=1 makes all of them hang with a
# child process.
mkdir -p "$T/stub"
cat > "$T/stub/make-open-sdk.sh" <<'STUB'
set -u
v='' core='' w='' o=''
while [ $# -gt 0 ]; do
  case $1 in
    --macos) v=$2; shift;;
    --core) core=-core;;
    -w) w=$2; shift;;
    -o) o=$2; shift;;
    --clang) shift;;
  esac
  shift
done
name=$v$core
# STUB_STEPS=1: print the headings of a build, as make-open-sdk.sh does
if [ -n "${STUB_STEPS:-}" ]; then
  for s in "Fetch" "Host tools" "Headers"; do echo "== $s"; sleep 1; done
fi
if [ "${STUB_EARLY:-}" = "$name" ]; then echo "stub: missing tools" >&2; exit 1; fi
mkdir -p "$w" "$o" "$STATE/running"
tarball=$o/MacOSX$v-open$core-sdk-unknown.tar.xz
echo "Build configuration" >&2
echo "log of $name" > "$w/build.log"
: > "$STATE/running/$name"
ls "$STATE/running" | wc -l | tr -d ' ' >> "$STATE/counts"
echo "$TMPDIR" >> "$STATE/tmpdirs"
if [ -n "${STUB_HANG:-}" ]; then
  : > "$TMPDIR/scratch"
  : > "$tarball.tmp"
  sleep 60 &
  echo $! >> "$STATE/pids"
  : > "$STATE/hanging-$name"
  wait
fi
# (the first of the list is the last to end)
case $name in 10.9*) sleep 3;; *) sleep 1;; esac
rm -f "$STATE/running/$name"
[ "${STUB_FAIL:-}" != "$name" ] || { echo "stub: failed" >&2; exit 1; }
if [ -z "${STUB_NOTARBALL:-}" ]; then
  echo "$name" > "$tarball"
  # (as lib/tarball.sh does)
  [ -z "${OPEN_SDK_MADE_LIST:-}" ] || echo "$tarball" >> "$OPEN_SDK_MADE_LIST"
fi
echo "   tree hash (${core:-full}): hash-$name  MacOSX$v.sdk"
STUB

# The driver: run_multi with the variables that make-open-sdk.sh sets
cat > "$T/driver.sh" <<'DRIVER'
set -euo pipefail
. "$ROOT/lib/common.sh"
. "$ROOT/lib/multi.sh"
SELF=$STUB DATA=$ROOT/data HELPERS=$ROOT/helpers
WORK=$RUN/work CLANG=clang MIN_GIVEN=0 MIN_DEPLOYMENT_TARGET='' FORCE=0 TREE_HASH=1 VERBOSE=0 STEPS=${STEPS_ARG:-} CLEAN='' SHOW=0
JOBS_GIVEN=${JOBS_GIVEN:-1}
VARIANT=full SDK_VERSION=26.5 IOS_VERSION=''
# OLD=1: tarballs and SHA256SUMS of an earlier run are there
if [ -n "${OLD:-}" ]; then
  mkdir -p "$RUN/out"
  for f in 10.9-open-core 10.13-open-core 10.15-open 12.3-open 26.5-open-core; do echo old > "$RUN/out/MacOSX$f-sdk-unknown.tar.xz"; done
  echo old > "$RUN/out/SHA256SUMS"
fi
[ -z "${HASH_FAIL:-}" ] || sha256_of() { return 1; }
run_multi "$RELEASE" "$RUN/out" "$LIST"
DRIVER

LIST5='10.9 core
10.13 core
10.15 full
12.3 full
26.5 core'

# start_env: a new directory for one run of the driver
start_env() {
  RUN=$T/run$n
  mkdir -p "$RUN/tmp" "$RUN/state"
}

# drive JOBS [VAR=VALUE...]: run the driver; sets rc, its output is in $T/err
drive() {
  local jobs=$1; shift
  start_env
  env ROOT="$ROOT" STUB="$T/stub" RUN="$RUN" STATE="$RUN/state" TMPDIR="$RUN/tmp" NUM_JOBS="$jobs" \
    LIST="$LIST5" RELEASE=1 "$@" "$BASH" "$T/driver.sh" > "$T/out" 2> "$T/err"
  rc=$?
}
max_running() { sort -n "$RUN/state/counts" | tail -n 1; }

drive 2
check "--jobs 2: all SDKs are made (status 0)" "$(is "$rc" 0)"
check "  never more than 2 at the same time, and 2 are" "$(is "$(max_running)" 2)"
check "  a line at the start of each" "$(is "$(grep -c '^make-open-sdk\.sh: start [1-5] of 5: ' "$T/err")" 5)"
check "  and at the end, with the seconds" "$(is "$(grep -c -E '^make-open-sdk\.sh: done [1-5] of 5: .*: ok, [0-9]+ s$' "$T/err")" 5)"
check "  the tree hashes are in the order of the list" "$(is "$(grep -o 'hash-[0-9.a-z-]*' "$T/err" | tr '\n' ' ')" "hash-10.9-core hash-10.13-core hash-10.15 hash-12.3 hash-26.5-core ")"
check "  SHA256SUMS names all" "$(is "$(wc -l < "$RUN/out/SHA256SUMS" | tr -d ' ')" 5)"
check "  every run has a TMPDIR of its own" "$(is "$(sort -u "$RUN/state/tmpdirs" | wc -l | tr -d ' ')" 5)"
check "  no temporary files are left" "$(is "$(ls "$RUN/tmp")" "")"

drive 9
check "--jobs 9 with 5 SDKs: 5 at the same time" "$(is "$rc $(max_running)" "0 5")"
drive 1
check "--jobs 1: one after the other" "$(is "$rc $(max_running)" "0 1")"
check "  with the headings of before" "$(is "$(grep -c '^==== SDK [1-5] of 5: ' "$T/err")" 5)"
check "  no hint at --jobs, which was given" "$(is "$(grep -c -e '-j NUM' "$T/err")" 0)"
drive 1 JOBS_GIVEN=0
check "without --jobs: one after the other" "$(is "$rc $(max_running)" "0 1")"
check "  the first line points to --jobs" "$(is "$(sed -n 1p "$T/err")" "make-open-sdk.sh: building 5 SDKs one after the other; -j NUM (--jobs NUM) builds several at once and is faster")"

drive 3 STUB_FAIL=10.13-core
check "--jobs 3, one failure: status 1" "$(is "$rc" 1)"
check "  the others are made" "$(is "$(find "$RUN/out" -name '*.tar.xz' | grep -c .)" 4)"
check "  the end line says failed" "$(is "$(grep -c -E 'done 2 of 5: macOS 10\.13 \(core\): failed, [0-9]+ s$' "$T/err")" 1)"
check "  and names the log" "$(is "$(grep -c "the log is $RUN/work/10.13-core/build.log$" "$T/err")" 1)"
check "  the final list" "$(is "$(sed -n '/1 of 5 SDKs failed:/,$p' "$T/err" | tail -n 1)" "  macOS 10.13 (core)")"
check "  no SHA256SUMS" "$([ ! -e "$RUN/out/SHA256SUMS" ] && echo ok || echo no)"
check "  no temporary files are left" "$(is "$(ls "$RUN/tmp")" "")"

drive 3 STUB_EARLY=12.3
check "a run that stops before its build: its message is shown" "$(is "$rc $(grep -c '^  stub: missing tools$' "$T/err")" "1 1")"

# SHA256SUMS: only for tarballs that this run made
sums() { cat "$RUN/out/SHA256SUMS" 2>/dev/null || echo none; }
drive 2 OLD=1
check "old SHA256SUMS: replaced" "$(is "$rc $(sums | grep -c -E '^[0-9a-f]{64}  MacOSX')" "0 5")"
drive 2 OLD=1 STUB_NOTARBALL=1
check "builds that make no tarball: the old ones get no SHA256SUMS" "$(is "$rc $(sums)" "1 none")"
drive 2 OLD=1 HASH_FAIL=1
check "a hash that fails: status 1, no SHA256SUMS" "$(is "$rc $(sums)" "1 none")"
check "  and no temporary file of it" "$(is "$(find "$RUN/out" -name 'SHA256SUMS*')" "")"
drive 2 OLD=1 STUB_FAIL=10.13-core
check "a failed build: the old SHA256SUMS is gone" "$(is "$rc $(sums)" "1 none")"
drive 2 OLD=1 STUB_NOTARBALL=1 STEPS_ARG="fetch headers"
check "--steps without tarball: status 0, the old SHA256SUMS stays" "$(is "$rc $(sums)" "0 old")"
check "  with a message" "$(is "$(grep -c '^make-open-sdk\.sh: no SHA256SUMS: --steps has no step tarball$' "$T/err")" 1)"

# a relative TMPDIR: the builds get absolute paths
start_env
(cd "$RUN" && env ROOT="$ROOT" STUB="$T/stub" RUN="$RUN" STATE="$RUN/state" TMPDIR=tmp NUM_JOBS=2 LIST="$LIST5" RELEASE=1 \
  "$BASH" "$T/driver.sh") > "$T/out" 2> "$T/err"
rc=$?
check "relative TMPDIR: the TMPDIR of every build is absolute" "$(is "$rc $(grep -c "^$RUN/tmp/open-sdk-multi" "$RUN/state/tmpdirs")" "0 5")"

# the terminal is closed while builds run
start_env
env ROOT="$ROOT" STUB="$T/stub" RUN="$RUN" STATE="$RUN/state" TMPDIR="$RUN/tmp" NUM_JOBS=3 LIST="$LIST5" RELEASE=1 \
  STUB_HANG=1 TERM=xterm python3 -I - "$BASH" "$T/driver.sh" "$RUN/state" 2> "$T/err" <<'PTY'
import glob, os, pty, select, sys, time
pid, fd = pty.fork()
if pid == 0:
    os.execv(sys.argv[1], [sys.argv[1], sys.argv[2]])
end = time.time() + 30
while len(glob.glob(sys.argv[3] + "/hanging-*")) < 3 and time.time() < end:
    if select.select([fd], [], [], 0.1)[0]:
        os.read(fd, 4096)
os.close(fd)
end = time.time() + 30
while time.time() < end:
    done, status = os.waitpid(pid, os.WNOHANG)
    if done:
        sys.exit(0)
    time.sleep(0.1)
os.kill(pid, 9)
sys.exit("the driver does not end")
PTY
rc=$?
alive=0
# (the pids are the sleeps of this stub; those that are left are stopped here)
for p in $(cat "$RUN/state/pids"); do if kill "$p" 2>/dev/null; then alive=$((alive + 1)); fi; done
check "closed terminal: the driver ends and stops the builds" "$(is "$rc $alive $(wc -l < "$RUN/state/pids" | tr -d ' ')" "0 0 3")"
check "  no temporary files are left" "$(is "$(ls "$RUN/tmp")" "")"

# signals: the runs and their child processes end, no temporary files and no unfinished tarball
# stop SIGNAL STATUS: set -m gives the driver a process group of its own, with SIGINT not ignored
stop() {
  local sig=$1 pid i=0 p alive=0
  start_env
  set -m
  env ROOT="$ROOT" STUB="$T/stub" RUN="$RUN" STATE="$RUN/state" TMPDIR="$RUN/tmp" NUM_JOBS=3 \
    LIST="$LIST5" RELEASE=1 STUB_HANG=1 "$BASH" "$T/driver.sh" > "$T/out" 2> "$T/err" &
  pid=$!
  set +m
  while [ "$(find "$RUN/state" -name 'hanging-*' | grep -c .)" -lt 3 ] && [ "$i" -lt 30 ]; do sleep 1; i=$((i + 1)); done
  # (to the group, like Ctrl+C; the runs are in groups of their own)
  kill -s "$sig" -- "-$pid"
  wait "$pid"
  rc=$?
  check "SIG$sig: status $2" "$(is "$rc" "$2")"
  for p in $(cat "$RUN/state/pids"); do ! kill -0 "$p" 2>/dev/null || alive=$((alive + 1)); done
  check "  three runs had started, no other one" "$(is "$(wc -l < "$RUN/state/pids" | tr -d ' ')" 3)"
  check "  their child processes have ended" "$(is "$alive" 0)"
  check "  no temporary files are left" "$(is "$(ls "$RUN/tmp")" "")"
  check "  no unfinished tarball" "$(is "$(ls "$RUN/out")" "")"
}
stop INT 130
stop TERM 143

# the progress line: the calculation
# calc CODE: run CODE with lib/multi.sh sourced; its output is in $T/out
calc() { env ROOT="$ROOT" T="$T" "$BASH" -c 'set -euo pipefail; . "$ROOT/lib/multi.sh"; '"$1" > "$T/out" 2> "$T/err"; rc=$?; }
result() { tr '\n' ' ' < "$T/out" | sed 's/ $//'; }
calc 'for k in core full core-i386; do multi_weight $k ""; done'
check "a full SDK weighs more than a core SDK, i386 too" "$(read -r c f i <<<"$(result)"; [ "$f" -gt "$c" ] && [ "$i" -gt "$c" ] && echo ok || echo no)"
calc 'multi_weight core "fetch"; multi_weight core "headers stubs"; multi_step_weights core'
check "  Fetch has no weight; -s counts only its steps" "$(is "$(awk 'NR == 1 { a = $0 } NR == 2 { b = $0 } $1 == "Headers" || $1 == "Stubs" { s += $2 } END { print a, b - s }' "$T/out")" "0 0")"
: > "$T/build.out"
calc 'multi_step_state core "$T/build.out"; multi_step_state core "$T/none"'
check "no output yet: nothing has ended" "$(is "$rc $(result)" "0 0 - 0 -")"
printf '%s\n' "== Fetch" "   x" "== Host tools" "   y" "== Headers" > "$T/build.out"
calc 'multi_step_state core "$T/build.out"; multi_step_weights core'
check "the ended steps count, the current one is named" "$(is "$(sed -n 1p "$T/out")" "$(awk '$1 == "Host" { print $2 " Headers" }' "$T/out")")"
calc 'for d in 0 1 999 1000; do multi_percent $d 1000; done; multi_percent 100000 100001'
check "100 per cent only when all has ended" "$(is "$(result)" "0 0 99 100 99")"

# the display, in a pseudo terminal of 70 columns
start_env
env ROOT="$ROOT" STUB="$T/stub" RUN="$RUN" STATE="$RUN/state" TMPDIR="$RUN/tmp" NUM_JOBS=2 LIST="$LIST5" RELEASE=1 \
  STUB_STEPS=1 TERM=xterm python3 -I - "$BASH" "$T/driver.sh" "$T/pty" <<'PTY'
import fcntl, os, pty, struct, sys, termios
pid, fd = pty.fork()
if pid == 0:
    fcntl.ioctl(2, termios.TIOCSWINSZ, struct.pack("HHHH", 24, 70, 0, 0))
    os.execv(sys.argv[1], [sys.argv[1], sys.argv[2]])
data = b""
while True:
    try:
        chunk = os.read(fd, 4096)
    except OSError:
        break
    if not chunk:
        break
    data += chunk
with open(sys.argv[3], "wb") as f:
    f.write(data)
status = os.waitpid(pid, 0)[1]
sys.exit(0 if status == 0 else 1)
PTY
rc=$?
tr '\r' '\n' < "$T/pty" | sed "s/$(printf '\033')\[K//g" > "$T/err"
check "in a terminal: the run works" "$(is "$rc" 0)"
grep '^make-open-sdk\.sh: [0-9]* %' "$T/err" > "$T/lines"
check "  progress lines with the steps of the runs" "$(grep -q '% *, [0-9] of 5 done | 10\.9 core: [A-Za-z]' "$T/lines" && echo ok || echo no)"
check "  cut at the width of the terminal" "$(is "$(awk 'length > 69' "$T/lines")" "")"
check "  the percentage never goes down" "$(awk '{ p = $2 + 0; if (p < last) bad = 1; last = p } END { print (NR && !bad && last > 0) ? "ok" : "no" }' "$T/lines")"
check "  the start and end lines stay as they are" "$(is "$(grep -c -E '^make-open-sdk\.sh: (start [1-5] of 5: macOS [0-9.]+ \((core|full)\)|done [1-5] of 5: macOS [0-9.]+ \((core|full)\): ok, [0-9]+ s)$' "$T/err")" 10)"
check "  the line is cleared at the end" "$(is "$(tail -c 400 "$T/pty" | tr '\r' '\n' | grep -c '^make-open-sdk\.sh: 5 SDKs made')" 1)"
drive 2 TERM=xterm
check "without a terminal: no progress line" "$(is "$rc $(grep -c ' %, ' "$T/err")" "0 0")"

exit "$fail"
