#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Host tools and shims for the Apple build scripts.
# Sourced by make-open-sdk.sh; not meant to be run on its own.

# ---------------------------------------------------------------------------
# Host tools
# ---------------------------------------------------------------------------
# host_line TOOL STATE: one line of the step host.
host_line() { printf '%-22s %s\n' "$1" "$2"; }

# host_build NAME FUNCTION SOURCE...: make $HOST/bin/NAME with "FUNCTION OUTFILE" from the files SOURCE (everything
# that the compile reads of the sources of the release).  In a run of several SDKs OPEN_SDK_HOST_CACHE is a
# directory that they share: a tool is compiled once for the same compiler and sources, and copied from there.
host_build() {
  local name=$1 fn=$2 key entry f pid digest how=copied nolock=0; shift 2
  if [ -x "$HOST/bin/$name" ]; then host_line "$name" present; return 0; fi
  if [ -z "${OPEN_SDK_HOST_CACHE:-}" ]; then
    host_line "$name" building
    "$fn" "$HOST/bin/$name"
    return 0
  fi
  { echo "$CLANG"; "$CLANG" --version 2>&1
    for f in "$@"; do
      digest=$(sha256_digest "$f") || die "cannot compute the SHA-256 of $f"
      echo "${f##*/} $digest"
    done; } > "$HOST/key"
  key=$(sha256_digest "$HOST/key") || die "cannot compute the SHA-256 of $HOST/key"
  rm -f "$HOST/key"
  entry=$OPEN_SDK_HOST_CACHE/$name-$key
  while [ ! -x "$entry" ]; do
    # (the lock is a link to the PID of the build that compiles: made atomically, and one of a build that
    # ended without the tool is seen)
    if ln -s "$$" "$entry.lock" 2>/dev/null; then
      if [ ! -x "$entry" ]; then
        host_line "$name" building
        how=built
        "$fn" "$entry.$$"
        mv "$entry.$$" "$entry"
      fi
      rm -f "$entry.lock"
      [ -x "$entry" ] || die "$entry is not executable (TMPDIR on a filesystem mounted noexec?)"
    elif pid=$(readlink "$entry.lock" 2>/dev/null); then
      nolock=0
      if kill -0 "$pid" 2>/dev/null; then sleep 1; else rm -f "$entry.lock"; fi
    else
      # (the lock is gone: look again; if there is none time after time, ln cannot make it)
      nolock=$((nolock + 1))
      [ "$nolock" -lt 20 ] || die "cannot make the lock $entry.lock"
    fi
  done
  cp "$entry" "$HOST/bin/$name"
  [ -x "$HOST/bin/$name" ] || die "cannot copy $entry"
  [ "$how" = built ] || host_line "$name" "from another build"
}

build_unifdef() {
  "$CLANG" -O1 -w -D__unused='__attribute__((unused))' -D__uintptr_t=uintptr_t \
    -include stdint.h -I"$HOST/inc" -o "$1" \
    "$SRC/developer_cmds/unifdef/unifdef.c"
}

build_decomment() { "$CLANG" -O1 -w -I"$HOST/inc2" -o "$1" "$SRC/xnu/SETUP/decomment/decomment.c"; }

# build_migcom OUTFILE: compile migcom in $WORK/build/migcom (a copy of its sources)
build_migcom() {
  local b=$WORK/build/migcom
  # yacc and flex can exist and still fail (see find_yacc)
  [ -n "${YACC:-}" ] || find_yacc || die "no working yacc (install bison or set OPEN_SDK_YACC)"
  rm -rf "$b.flex"; mkdir -p "$b.flex"
  printf '%%%%\n. ;\n' > "$b.flex/t.l"
  (cd "$b.flex" && flex t.l) >/dev/null 2>&1 || die "flex does not work"
  rm -rf "$b.flex"
  # The shim headers replace Mach headers that a Linux host lacks.  On BSD and
  # macOS they would hide the host's own sys/_types.h and machine/types.h,
  # so they come last there.
  local shim_inc=(-I "$HOST/migshim")
  [ "$(uname -s)" = Linux ] || shim_inc=(-idirafter "$HOST/migshim")
  (cd "$b" && "$YACC" $YACC_FLAGS -d -o parser.c parser.y && cp parser.h y.tab.h && flex -o lexxer.c lexxer.l &&
    "$CLANG" -w -O1 -std=gnu99 -D_GNU_SOURCE -DMIG_VERSION='"bootstrap_cmds"' \
      -D__unused='__attribute__((unused))' -include sys/types.h -include stdlib.h \
      -include string.h -include unistd.h -include "$HOST/migshim/open_sdk_shim.h" -I. "${shim_inc[@]}" -o "$1" \
      error.c global.c header.c lexxer.c mig.c parser.c routine.c server.c statement.c \
      string.c type.c user.c utils.c)
}

step_host() {
  log "Host tools"
  # The tools depend on the sources of three projects: build them again when
  # --macos changes the tags (a work directory can serve several releases).
  local p stamp=
  for p in bootstrap_cmds developer_cmds xnu; do
    [ -f "$SRC/$p/.open-sdk-tag" ] || die "no sources of $p in $SRC (step fetch)"
    stamp="$stamp $p $(cat "$SRC/$p/.open-sdk-tag")"
  done
  # (|| true: there is no stamp before the first build)
  if [ "$(cat "$HOST/.stamp" 2>/dev/null || true)" != "$stamp" ]; then
    rm -rf "${HOST:?}"
  fi
  mkdir -p "$HOST/bin" "$HOST/inc/sys" "$HOST/inc2" "$HOST/migshim"
  # unifdef (developer_cmds), BSD licensed
  # (developer_cmds before about 66 has no tree.h: xnu has the same BSD header)
  if [ -f "$SRC/developer_cmds/unifdef/tree.h" ]; then
    cp "$SRC/developer_cmds/unifdef/tree.h" "$HOST/inc/sys/tree.h"
  else
    cp "$SRC/xnu/bsd/sys/tree.h" "$HOST/inc/sys/tree.h"
  fi
  host_build unifdef build_unifdef "$SRC/developer_cmds/unifdef/unifdef.c" "$HOST/inc/sys/tree.h"
  # decomment (xnu/SETUP)
  printf '#include <stdlib.h>\n#include <string.h>\n#include <unistd.h>\n' > "$HOST/inc2/libc.h"
  host_build decomment build_decomment "$SRC/xnu/SETUP/decomment/decomment.c"
  # migcom (bootstrap_cmds).  Needs a handful of Mach types; give it tiny
  # shim headers instead of the full xnu headers.
  if [ ! -x "$HOST/bin/migcom" ]; then
    rm -rf "$WORK/build/migcom"; mkdir -p "$WORK/build/migcom"
    cp "$SRC"/bootstrap_cmds/migcom.tproj/* "$WORK/build/migcom/"
    make_mig_shim
    (cd "$HOST/migshim" && find . -type f | sort) > "$HOST/migshim.list"
    local shims=() f
    while IFS= read -r f; do shims+=("$HOST/migshim/$f"); done < "$HOST/migshim.list"
    rm -f "$HOST/migshim.list"
    host_build migcom build_migcom "$WORK"/build/migcom/* "${shims[@]}"
  else
    host_line migcom present
  fi
  cp "$SRC/bootstrap_cmds/migcom.tproj/mig.sh" "$HOST/bin/mig"
  # (#!/bin/bash: the BSDs have bash in /usr/local/bin)
  sed_inplace "$HOST/bin/mig" '1s|^#!.*|#!/usr/bin/env bash|; s#^arch=`/usr/bin/arch`#arch=x86_64#; s#/usr/bin/mktemp#mktemp#'
  make_shims
  echo "$stamp" > "$HOST/.stamp"
}

make_mig_shim() {
  local X=$SRC/xnu/osfmk/mach S=$HOST/migshim
  mkdir -p "$S/machine" "$S/mach/machine" "$S/sys/_types" "$S/libkern"
  cp "$X"/{message,port,vm_types,boolean,kern_return,std_types,ndr,error}.h "$S/mach/"
  echo '#include <limits.h>' > "$S/machine/limits.h"
  printf '#include <stdint.h>\ntypedef uint64_t user_addr_t;typedef uint64_t user_size_t;typedef int64_t user_ssize_t;typedef uint64_t user_long_t;\n' > "$S/machine/types.h"
  cat > "$S/mach/machine/vm_types.h" <<'EOF'
#include <stdint.h>
typedef uintptr_t vm_offset_t; typedef uintptr_t vm_size_t;
typedef uint64_t mach_vm_address_t; typedef uint64_t mach_vm_offset_t; typedef uint64_t mach_vm_size_t;
typedef uint64_t vm_map_offset_t; typedef uint64_t vm_map_address_t; typedef uint64_t vm_map_size_t;
typedef uint64_t vm32_offset_t; typedef uint32_t natural_t; typedef int integer_t;
typedef uintptr_t mach_port_context_t;
EOF
  printf 'typedef int kern_return_t;\n#define KERN_SUCCESS 0\n#define KERN_NO_ACCESS 8\n' > "$S/mach/machine/kern_return.h"
  echo 'typedef unsigned int boolean_t;' > "$S/mach/machine/boolean.h"
  # newer xnu (macOS 26) declares options with __options_decl from sys/cdefs.h
  cat > "$S/open_sdk_shim.h" <<'EOF2'
#ifndef OPEN_SDK_SHIM_H
#define OPEN_SDK_SHIM_H
#include <stdint.h>
#define __options_decl(_name, _type, ...) typedef _type _name; enum __VA_ARGS__
#define __enum_decl(_name, _type, ...) typedef _type _name; enum __VA_ARGS__
#endif
EOF2
  touch "$S/sys/appleapiopts.h" "$S/TargetConditionals.h" "$S/libkern/OSByteOrder.h"
  cat > "$S/Availability.h" <<'EOF'
#include <stdint.h>
#define __API_AVAILABLE(...)
#define __API_UNAVAILABLE(...)
#define __API_DEPRECATED(...)
#define __WATCHOS_PROHIBITED
#define __TVOS_PROHIBITED
#define __enum_decl(name, type, ...) typedef type name; enum __VA_ARGS__
#define __options_decl(name, type, ...) typedef type name; enum __VA_ARGS__
#define __kernel_ptr_semantics
#define __kernel_data_semantics
#define __sized_by(x)
#define __counted_by(x)
#define __unsafe_indexable
#define __single
#define __indexable
#define __bidi_indexable
EOF
  printf '#define __ptrauth(...)\n#define __ptrauth_objc_isa_pointer\n#define __ptrauth_restricted_intptr(...)\n' > "$S/ptrauth.h"
  echo '#include <stdint.h>' > "$S/sys/_types.h"
  echo 'typedef unsigned int mach_port_t;' > "$S/sys/_types/_mach_port_t.h"
  echo '#include <stdint.h>' > "$S/sys/_types/_uuid_t.h"
}

# sh_quote STRING: STRING as one word for sh (in single quotes)
sh_quote() { printf "'%s'" "$(printf '%s' "$1" | sed "s/'/'\\\\''/g")"; }

make_shims() {
  local b=$HOST/bin inst
  # `ed - FILE < strip-header.ed` as used by Libc/xcodescripts/headers.sh
  cat > "$b/ed" <<'EOF'
#!/bin/sh
sed '/^\/\/Begin-Libc$/,/^\/\/End-Libc$/d' "$2" > "$2.open-sdk-ed.$$" && cat "$2.open-sdk-ed.$$" > "$2"
rm -f "$2.open-sdk-ed.$$"
EOF
  # xcrun -find TOOL for Apple build scripts
  cat > "$b/xcrun" <<'EOF'
#!/bin/sh
tool=
while [ $# -gt 0 ]; do case "$1" in -find) tool=$2; shift 2;; -sdk|--sdk) shift 2;; *) shift;; esac; done
d=$(dirname "$0")
case "$tool" in
  mig) echo "$d/mig";; cc|clang) echo "$d/mig-cc";; unifdef) echo "$d/unifdef";;
  *) command -v "$tool" || exit 1;;
esac
EOF
  # the C preprocessor behind mig.sh: translate -arch into -target
  cat > "$b/mig-cc" <<'EOF'
#!/bin/sh
args=""
while [ $# -gt 0 ]; do
  case "$1" in
    -arch) case "$2" in
             i386) args="$args -target i386-apple-macosx10.13";;
             x86_64*) args="$args -target x86_64-apple-macosx10.13";;
             *) args="$args -target arm64-apple-macosx11.0";; esac; shift 2;;
    -isysroot) shift 2;;
    *) args="$args $1"; shift;;
  esac
done
EOF
  # the osfmk of the release's xnu after every -I (-idirafter): needed by xnu before 7195, whose
  # mach_install_mig.sh has no -I of osfmk (mach/std_types.defs came from the SDK); with a later
  # xnu the -I of the script finds the same files first
  printf 'exec ${CLANG:-clang} $args -idirafter %s\n' "$(sh_quote "$SRC/xnu/osfmk")" >> "$b/mig-cc"
  # install without -o and -g: the scripts of xnu before macOS 10.12 (libsyscall) call `install -o 0`, which
  # fails as a user.  The shim runs the install of the PATH, found now (the scripts run with another PATH).
  inst=$(command -v install) || die "no install in the PATH"
  [ "$inst" != "$b/install" ] || die "the install of the PATH is the shim $b/install: take $b out of the PATH"
  cat > "$b/install" <<'EOF'
#!/usr/bin/env bash
args=()
while [ $# -gt 0 ]; do
  case "$1" in -o|-g) shift 2;; *) args+=("$1"); shift;; esac
done
EOF
  printf 'exec %s "${args[@]}"\n' "$(sh_quote "$inst")" >> "$b/install"
  chmod +x "$b/ed" "$b/xcrun" "$b/mig-cc" "$b/mig" "$b/install"
}
