#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Several SDKs in one run: --macos LIST, --release, --release-all, --release-other-platforms and
# --release-all-platforms.
# Sourced by make-open-sdk.sh; not meant to be run on its own.
#
# The script calls itself once for every SDK (run_multi), several at the same time with --jobs, each with its own
# work directory <work-dir>/<release>[-core] or <work-dir>/<platform>-<version>.  The clones in src/ are not
# shared: src/<project> holds one tag, and the releases use different tags, so
# a shared src/ would be cloned again whenever the release changes.

# tarball_name RELEASE VARIANT LABEL: the file name of a tarball (LABEL: generator_label)
tarball_name() {
  case $2 in
    full) echo "${PLAT_SDK_NAME:-MacOSX}$1-open-sdk-$3.tar.xz";;
    *)    echo "${PLAT_SDK_NAME:-MacOSX}$1-open-core-sdk-$3.tar.xz";;
  esac
}

# expand_macos_list LIST VARIANT: the SDKs that --macos LIST (a comma-separated
# list of releases, or "all") names, as "RELEASE VARIANT" lines in the order of
# the list (all: of data/releases.txt), a release once.  VARIANT is the one of
# --core (core) or not (full).  Without --core, "all" makes the core SDK of the
# releases that have no full SDK; a release that is named has to have one.
# Status 2 for a bad list or a full SDK that does not exist, 1 for an unknown release.
expand_macos_list() {
  local list=$1 variant=$2 v seen=" "
  if [ "$list" = all ]; then
    for v in $(releases); do
      if [ "$variant" = core ] || ! releases full | grep -xF "$v" > /dev/null; then echo "$v core"; else echo "$v full"; fi
    done
    return 0
  fi
  if ! printf '%s\n' "$list" | grep -Eq '^[0-9]+\.[0-9]+(,[0-9]+\.[0-9]+)*$'; then
    echo "make-open-sdk.sh: --macos expects a version like 26.5, a comma-separated list (14.3,26.5) or all, not '$list'" >&2
    return 2
  fi
  for v in $(printf '%s\n' "$list" | tr , ' '); do
    case $seen in *" $v "*) continue;; esac
    seen="$seen$v "
    if ! releases | grep -xF "$v" > /dev/null; then
      echo "make-open-sdk.sh: no manifest for macOS $v; releases with a manifest: $(releases | tr '\n' ' ')" >&2
      return 1
    fi
    if [ "$variant" = full ] && ! releases full | grep -xF "$v" > /dev/null; then
      echo "make-open-sdk.sh: the full SDK is made for macOS $(releases full | head -n 1) and later; use --core for macOS $v" >&2
      return 2
    fi
    echo "$v $variant"
  done
}

# expand_release_list COLUMN: the SDKs of --release (COLUMN 7, published) or
# --release-all (3, variants), as "RELEASE VARIANT" lines, the full SDK of a
# release before its core SDK
expand_release_list() {
  local v var
  for v in $(releases); do
    for var in full core; do
      case ,$(release_value "$v" "$1"), in *",$var,"*) echo "$v $var";; esac
    done
  done
}

# expand_other_platforms: the SDKs of --release-other-platforms (data/release-other-platforms.txt),
# as "VERSION core PLATFORM" lines
expand_other_platforms() { data_lines "$DATA/release-other-platforms.txt" | awk '{ print $2, "core", $1 }'; }

# multi_sdk_name PLATFORM: the prefix of the SDK directory of PLATFORM (iPhoneOS; empty: MacOSX)
multi_sdk_name() {
  # (a subshell: set_platform sets the variables of the platform; it accepts only the core SDK)
  # shellcheck disable=SC2034  # read by set_platform
  ( IOS_VERSION='' VARIANT=core; set_platform "${1:-macosx}"; echo "$PLAT_SDK_NAME" )
}

# The runs of --jobs above 1.  multi_start puts each one in the background, in a
# process group of its own, so that multi_exit can stop it with everything that it
# started.  Each gets its own TMPDIR in MULTI_DIR; its output goes to
# MULTI_DIR/<n>.out and <n>.err and, when it ends, "STATUS SECONDS" to <n>.status.
# The arrays are indexed by the number of the SDK; MULTI_RUNNING has the numbers
# of the runs that have not ended.
# The traps of the signals only set MULTI_STOP to the exit status; multi_wait exits
# then, so that a signal during multi_start does not leave a run behind.  multi_exit
# stops the runs that have not ended.
MULTI_DIR='' MULTI_RUNNING='' MULTI_TOTAL=0 MULTI_STOP=''
MULTI_PIDS=() MULTI_TITLES=() MULTI_WORKS=() MULTI_TARBALLS=()

# The progress line: with more than one job and a terminal on stderr, multi_wait redraws one line of stderr:
# "make-open-sdk.sh: 46 %, 5 of 15 done | 12.3 full: Frameworks | 26.5 full: Stubs".  The percentage is the weight
# of the steps that have ended of the weight of all steps of all SDKs.  The steps of a run are the "== Step" lines
# of its output, which are those of its build.log; MULTI_DIR/<n>.out has only those of this run.
# MULTI_KIND[n] is "full" or "core", with "-i386" for an SDK with i386; MULTI_NAMES[n] the name in the line.
MULTI_PROGRESS=0 MULTI_DRAWN=0 MULTI_PERCENT=0 MULTI_WEIGHT=0
MULTI_KIND=() MULTI_NAMES=() MULTI_WEIGHTS=()

# multi_step_weights KIND: "heading weight" lines of the steps of a build, in tenths of a second, measured
# with 2 CPUs (macOS 26.5, 10.13 for i386).  Fetch has no weight (it depends on the network and on what is there).
multi_step_weights() {
  local host=11 headers=50 stubs=47 cxx=4 meta=5 tarball=22 libs=0 frameworks=0
  case $1 in full*) headers=53 stubs=57 libs=34 frameworks=74 meta=7 tarball=26;; esac
  case $1 in *-i386) headers=31 stubs=44 cxx=170;; esac
  printf '%s\n' "Host $host" "Headers $headers" "Stubs $stubs" "CXX $cxx" "Libs $libs" "Frameworks $frameworks" \
    "Meta $meta" "Tarball $tarball"
}

# multi_weight KIND STEPS: the weight of a build of KIND with the steps STEPS ("" for all of its kind)
multi_weight() {
  multi_step_weights "$1" | awk -v steps=" $2 " '
    { name = tolower($1) } steps == "  " || index(steps, " " name " ") { sum += $2 }
    END { print sum + 0 }'
}

# multi_step_state KIND OUTPUT: "WEIGHT STEP" of a running build with the output OUTPUT: the weight of the steps
# that have ended (those before the last "== " line) and the name of the current one ("-" before the first)
multi_step_state() {
  # (|| true: no output yet)
  { multi_step_weights "$1"; cat "$2" 2>/dev/null || true; } | awk '
    !seen && /^[A-Za-z]+ [0-9]+$/ { w[$1] = $2; next }
    /^== / { seen = 1; ended += last; step = $2; sub(/:$/, "", step); last = w[step] + 0 }
    END { print ended + 0, (step == "" ? "-" : step) }'
}

# multi_percent ENDED ALL: the percentage of the weight ENDED of ALL; 100 only if all has ended
multi_percent() {
  awk -v d="$1" -v a="$2" 'BEGIN { p = a > 0 ? int(d * 100 / a) : 0; if (d < a && p > 99) p = 99; print p }'
}

# multi_width: the columns of the terminal of stderr, read every time (its size can change)
multi_width() {
  local size
  size=$(stty size <&2 2>/dev/null) || size=
  size=${size#* }
  case $size in ''|*[!0-9]*|0) size=80;; esac
  echo "$size"
}

# multi_clear: remove the progress line, before another line is printed
multi_clear() {
  [ "$MULTI_DRAWN" = 0 ] || printf '\r\033[K' >&2
  MULTI_DRAWN=0
}

multi_draw() {
  local i=0 state ended=0 finished=0 running='' line width pct
  [ "$MULTI_PROGRESS" = 1 ] || return 0
  while [ "$i" -lt "$MULTI_TOTAL" ]; do
    i=$((i + 1))
    [ -n "${MULTI_PIDS[$i]:-}" ] || continue   # (not started)
    case "$MULTI_RUNNING " in
      *" $i "*)
        state=$(multi_step_state "${MULTI_KIND[$i]}" "$MULTI_DIR/$i.out")
        ended=$((ended + ${state%% *}))
        [ "${state#* }" = - ] || running="$running | ${MULTI_NAMES[$i]}: ${state#* }";;
      *) ended=$((ended + ${MULTI_WEIGHTS[$i]})) finished=$((finished + 1));;
    esac
  done
  pct=$(multi_percent "$ended" "$MULTI_WEIGHT")
  [ "$pct" -le "$MULTI_PERCENT" ] || MULTI_PERCENT=$pct   # (never down)
  line="make-open-sdk.sh: $MULTI_PERCENT %, $finished of $MULTI_TOTAL done$running"
  width=$(multi_width)
  # (one column less: a line that fills the last one wraps on some terminals)
  printf '\r%s\033[K' "${line:0:$((width - 1))}" >&2
  MULTI_DRAWN=1
}

# multi_start N WORKDIR OPTION...: start the run of SDK N of MULTI_TOTAL (MULTI_TITLES[N]
# is set) with OPTION...
multi_start() {
  local i=$1; shift
  MULTI_WORKS[$i]=$1; shift
  mkdir "$MULTI_DIR/$i.tmp"
  multi_clear
  echo "make-open-sdk.sh: start $i of $MULTI_TOTAL: ${MULTI_TITLES[$i]}" >&2
  # (set -m: a process group for the run; not for the whole script, because the
  # commands in the foreground would get one too and Ctrl+C would not reach the script)
  set -m
  (
    set +m +e
    t0=$SECONDS
    TMPDIR=$MULTI_DIR/$i.tmp "$BASH" "$SELF/make-open-sdk.sh" "$@" > "$MULTI_DIR/$i.out" 2> "$MULTI_DIR/$i.err"
    echo "$? $((SECONDS - t0))" > "$MULTI_DIR/$i.new"
    mv "$MULTI_DIR/$i.new" "$MULTI_DIR/$i.status"
  ) < /dev/null &
  MULTI_PIDS[$i]=$!
  set +m
  MULTI_RUNNING="$MULTI_RUNNING $i"
}

# multi_reap: report the runs that have ended and take them out of MULTI_RUNNING
multi_reap() {
  local i rc secs left=''
  for i in $MULTI_RUNNING; do
    if [ ! -f "$MULTI_DIR/$i.status" ] && kill -0 "${MULTI_PIDS[$i]}" 2>/dev/null; then
      left="$left $i"
      continue
    fi
    rc=1 secs='?'   # (no status file: the run was killed)
    [ ! -f "$MULTI_DIR/$i.status" ] || read -r rc secs < "$MULTI_DIR/$i.status"
    wait "${MULTI_PIDS[$i]}" 2>/dev/null || true   # (|| true: the status is in the file)
    multi_clear
    if [ "$rc" = 0 ]; then
      echo "make-open-sdk.sh: done $i of $MULTI_TOTAL: ${MULTI_TITLES[$i]}: ok, $secs s" >&2
    else
      echo "make-open-sdk.sh: done $i of $MULTI_TOTAL: ${MULTI_TITLES[$i]}: failed, $secs s" >&2
      # A run that stopped before its build started wrote no build.log (one that is
      # there is of an earlier run): show what it printed
      if grep -x 'Build configuration' "$MULTI_DIR/$i.err" > /dev/null 2>&1; then
        echo "  the log is ${MULTI_WORKS[$i]}/build.log" >&2
      else
        cat "$MULTI_DIR/$i.out" "$MULTI_DIR/$i.err" 2>/dev/null | tail -n 20 | sed 's/^/  /' >&2
      fi
      : > "$MULTI_DIR/$i.failed"
    fi
  done
  MULTI_RUNNING=$left
}

# multi_wait NUM: wait until fewer than NUM runs are running
multi_wait() {
  local running
  while :; do
    [ -z "$MULTI_STOP" ] || exit "$MULTI_STOP"
    multi_reap
    # shellcheck disable=SC2086
    running=$(set -- $MULTI_RUNNING; echo $#)
    [ "$running" -ge "$1" ] || return 0
    multi_draw
    # (|| true: a signal ends sleep too; the trap has set MULTI_STOP then)
    sleep 1 || true
  done
}

# multi_alive: is a process of one of the running runs left?
multi_alive() {
  local i
  for i in $MULTI_RUNNING; do
    ! kill -s 0 -- "-${MULTI_PIDS[$i]}" 2>/dev/null || return 0
  done
  return 1
}

# multi_exit: the EXIT trap of run_multi.  Runs that have not ended (a signal, or an
# error of run_multi) are stopped with everything that they started (SIGTERM to their
# process groups, SIGKILL after 10 seconds) and their unfinished tarballs deleted;
# then MULTI_DIR is deleted.
multi_exit() {
  local i n=0
  # (a closed terminal: a message that cannot be written must not end the trap before the builds are stopped)
  set +e
  trap '' INT TERM HUP PIPE
  multi_clear
  if [ -n "$MULTI_RUNNING" ]; then
    echo "make-open-sdk.sh: stopping the builds" >&2
    # (|| true in this function: the group can be gone already)
    for i in $MULTI_RUNNING; do kill -s TERM -- "-${MULTI_PIDS[$i]}" 2>/dev/null || true; done
    while multi_alive && [ "$n" -lt 10 ]; do sleep 1; n=$((n + 1)); done
    for i in $MULTI_RUNNING; do
      kill -s KILL -- "-${MULTI_PIDS[$i]}" 2>/dev/null || true
      wait "${MULTI_PIDS[$i]}" 2>/dev/null || true
      rm -f "${MULTI_TARBALLS[$i]}.tmp"
    done
  fi
  rm -rf "$MULTI_DIR"
}

# run_multi RELEASE_MODE OUTDIR LIST: make the SDKs of LIST ("RELEASE VARIANT"
# or "VERSION VARIANT PLATFORM" lines) one after the other, or up to NUM_JOBS at the same time, each by a run of this script in the work
# directory $WORK/<release>[-core] or $WORK/<platform>-<version>, the tarballs in OUTDIR.  The others are made
# even if one fails; the status is 1 then.  With --clean, --clean-all or
# --show-config the run only does that for every SDK.  RELEASE_MODE=1
# (--release and the other --release-* options): SHA256SUMS of the tarballs in OUTDIR, if all were
# made.
run_multi() {
  local release=$1 out=$2 list=$3 v var plat sub title args n=0 i total failed='' rc tmp label sums name digest write_sums=0 s parallel=0 cpus
  total=$(printf '%s\n' "$list" | wc -l | tr -d ' ')
  if [ "$NUM_JOBS" -gt 1 ] && [ -z "$CLEAN" ] && [ "$SHOW" = 0 ]; then parallel=1; fi
  if [ "$JOBS_GIVEN" = 0 ] && [ -z "$CLEAN" ] && [ "$SHOW" = 0 ]; then
    echo "make-open-sdk.sh: building $total SDKs one after the other; -j NUM (--jobs NUM) builds several at once and is faster" >&2
  fi
  MULTI_DIR=$(mktemp -d "${TMPDIR:-/tmp}/open-sdk-multi.XXXXXX") || die "cannot make a temporary directory"
  # (absolute also with a relative TMPDIR: the builds and lib/host.sh use it from other directories)
  case $MULTI_DIR in /*) ;; *) MULTI_DIR=$PWD/$MULTI_DIR;; esac
  tmp=$MULTI_DIR/output
  : > "$tmp"
  trap multi_exit EXIT
  # the builds compile the host tools once (lib/host.sh)
  mkdir "$MULTI_DIR/host-cache"
  export OPEN_SDK_HOST_CACHE="$MULTI_DIR/host-cache"
  # SHA256SUMS: only if the builds make tarballs; an old one would not fit them
  if [ "$release" = 1 ] && [ -z "$CLEAN" ] && [ "$SHOW" = 0 ]; then
    for s in ${STEPS:-tarball}; do
      [ "$s" != tarball ] || write_sums=1
    done
    if [ "$write_sums" = 1 ]; then rm -f "$out/SHA256SUMS" || die "cannot remove $out/SHA256SUMS"; fi
  fi
  # the step tarball of each build adds the tarball that it has made (lib/tarball.sh)
  : > "$MULTI_DIR/made"
  export OPEN_SDK_MADE_LIST="$MULTI_DIR/made"
  if [ "$parallel" = 1 ]; then
    MULTI_TOTAL=$total
    # each build gets its share of the CPUs: the CPUs divided by the number of builds at a time, at least 1
    cpus=$(cpu_count) || die "cannot count the CPUs"
    cpus=$((cpus / (NUM_JOBS < total ? NUM_JOBS : total)))
    [ "$cpus" -ge 1 ] || cpus=1
    export OPEN_SDK_CPUS=$cpus
    if [ -t 2 ] && [ "${TERM:-}" != dumb ]; then MULTI_PROGRESS=1; fi
    # the weight of every build, for the percentage
    while read -r v var plat; do
      n=$((n + 1))
      MULTI_KIND[$n]=$var
      if [ -z "$plat" ]; then
        MULTI_NAMES[$n]="$v $var"
        case ,$(release_value "$v" 6), in *,i386,*) MULTI_KIND[$n]=$var-i386;; esac
      else
        MULTI_NAMES[$n]="$(multi_sdk_name "$plat") $v"
      fi
      MULTI_WEIGHTS[$n]=$(multi_weight "${MULTI_KIND[$n]}" "$STEPS")
      MULTI_WEIGHT=$((MULTI_WEIGHT + MULTI_WEIGHTS[n]))
    done <<EOF
$list
EOF
    n=0
    label=$(generator_label "$(generator_commit)")
    # (a signal that was ignored when the script started stays ignored)
    trap 'MULTI_STOP=130' INT
    trap 'MULTI_STOP=143' TERM
    trap 'MULTI_STOP=129' HUP
  fi
  while read -r v var plat; do
    n=$((n + 1))
    if [ -n "$plat" ]; then
      sub=$plat-$v title="$(multi_sdk_name "$plat") $v"
      args=(--platform "$plat")
      case $v in 26.*) args+=(--macos "$v");; *) args+=(--ios-version "$v");; esac
    else
      sub=$v title="macOS $v"
      [ "$var" = full ] || sub=$v-core
      args=(--macos "$v")
    fi
    args+=(-w "$WORK/$sub" -o "$out" --clang "$CLANG")
    # (the default of each release, data/releases.txt, unless the user named one)
    if [ "$MIN_GIVEN" = 1 ]; then args+=(--min-deployment-target "$MIN_DEPLOYMENT_TARGET"); fi
    if [ "$var" = core ]; then args+=(--core); fi
    if [ "$FORCE" = 1 ]; then args+=(--force); fi
    if [ "$TREE_HASH" = 1 ]; then args+=(--tree-hash); fi
    if [ "$VERBOSE" = 1 ]; then args+=(-v); fi
    if [ -n "$STEPS" ]; then args+=(-s "$STEPS"); fi
    case $CLEAN in
      build) args+=(--clean);;
      all) args+=(--clean-all);;
      *) if [ "$SHOW" = 1 ]; then args+=(--show-config); fi;;
    esac
    if [ "$parallel" = 1 ]; then
      multi_wait "$NUM_JOBS"
      MULTI_TITLES[$n]="$title ($var)"
      MULTI_TARBALLS[$n]=$out/$(PLAT_SDK_NAME=$(multi_sdk_name "$plat"); tarball_name "$v" "$var" "$label")
      multi_start "$n" "$WORK/$sub" "${args[@]}"
      continue
    fi
    if [ -z "$CLEAN" ] && [ "$SHOW" = 0 ]; then
      printf '\n==== SDK %s of %s: %s (%s)\n\n' "$n" "$total" "$title" "$var" >&2
    elif [ "$n" -gt 1 ]; then echo
    fi
    # (set +e: a failed SDK does not stop the others)
    set +e
    bash "$SELF/make-open-sdk.sh" "${args[@]}" | tee -a "$tmp"
    rc=${PIPESTATUS[0]}
    set -e
    if [ "$rc" -ne 0 ]; then failed="$failed
  $title ($var)"; fi
  done <<EOF
$list
EOF
  if [ "$parallel" = 1 ]; then
    multi_wait 1
    multi_clear
    trap - INT TERM HUP
    # the output and the failures in the order of the list
    i=0
    while [ "$i" -lt "$n" ]; do
      i=$((i + 1))
      cat "$MULTI_DIR/$i.out" >> "$tmp"
      [ ! -f "$MULTI_DIR/$i.failed" ] || failed="$failed
  ${MULTI_TITLES[$i]}"
    done
  fi
  if [ "$CLEAN" = all ]; then
    # the directory of the SDKs, if nothing else is in it
    rmdir "$WORK" 2>/dev/null || true   # (|| true: it has other files, or it is not there)
  fi
  if [ -n "$CLEAN" ] || [ "$SHOW" = 1 ]; then
    [ -z "$failed" ] || { echo "make-open-sdk.sh: failed:$failed" >&2; return 1; }
    return 0
  fi
  echo >&2
  if [ "$TREE_HASH" = 1 ]; then
    echo "Tree hashes" >&2
    grep 'tree hash' "$tmp" | sed 's/^ *//; s/^/  /' >&2 || true   # (|| true: no line if no SDK was made)
    echo >&2
  fi
  if [ -n "$failed" ]; then
    echo "make-open-sdk.sh: $(printf '%s\n' "$failed" | awk 'NF' | wc -l | tr -d ' ') of $total SDKs failed:$failed" >&2
    return 1
  fi
  echo "make-open-sdk.sh: $total SDKs made in $out" >&2
  if [ "$release" = 1 ] && [ "$write_sums" = 0 ]; then
    echo "make-open-sdk.sh: no SHA256SUMS: --steps has no step tarball" >&2
  elif [ "$release" = 1 ]; then
    label=$(generator_label "$(generator_commit)")
    sums=$out/SHA256SUMS
    # the format of sha256sum and shasum -a 256, sorted by file name
    while read -r v var plat; do PLAT_SDK_NAME=$(multi_sdk_name "$plat"); tarball_name "$v" "$var" "$label"; done <<EOF | sort > "$sums.names"
$list
EOF
    : > "$sums.new"
    while read -r name; do
      [ -f "$out/$name" ] && grep -xF "$out/$name" "$MULTI_DIR/made" > /dev/null ||
        { rm -f "$sums.names" "$sums.new"; die "$out/$name was not made by this run, no SHA256SUMS"; }
      digest=$(sha256_digest "$out/$name") ||
        { rm -f "$sums.names" "$sums.new"; die "cannot compute the SHA-256 of $out/$name, no SHA256SUMS"; }
      printf '%s  %s\n' "$digest" "$name" >> "$sums.new"
    done < "$sums.names"
    rm -f "$sums.names"
    mv "$sums.new" "$sums"
    echo "make-open-sdk.sh: $sums" >&2
  fi
}
