#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Stub libraries: libSystem, libresolv and libiconv.
# Sourced by make-open-sdk.sh; not meant to be run on its own.

# ---------------------------------------------------------------------------
# Stub libraries
# ---------------------------------------------------------------------------
step_stubs() {
  mkdir -p "$STAGE_LIB" "$STAGE_WORK"
  log "Stubs"
  echo "libSystem"
  stubs_libsystem_headers
  # the parts of libSystem whose headers are only in the full SDK
  if [ "$VARIANT" = full ]; then
    stubs_dnssd
    stubs_commoncrypto
    stubs_launchd
    stubs_xpc
  fi
  stubs_compiler_rt
  stubs_keymgr
  stubs_csu
  stubs_libunwind
  stubs_spi
  [ "$PLATFORM" = macosx ] || stubs_mach_vm
  stubs_cut "$STAGE_WORK/libsystem.syms"
  stubs_libsystem_tbd
  stubs_libgcc_s
  echo "libresolv"
  stubs_libresolv
  stubs_libiconv
  # (the macOS core SDK has no libobjc; the full macOS SDK makes it in the step libs)
  [ "$PLATFORM" = macosx ] || libs_libobjc
}

# stubs_libsystem_headers: the symbols of libSystem that the headers of the
# step headers declare and the system call stubs (libsystem.syms; the next
# functions add to it)
stubs_libsystem_headers() {
  python3 -I "$HELPERS/syscall_syms.py" "$SRC/xnu" "$STAGE_WORK" "$STAGE_WORK/syscalls.syms" --archs "$TBD_ARCHS" --map-platform "$PLAT_MAP" ||
    die "the system call stubs of xnu could not be listed"
  local newer=()
  [ -z "${IOS_VERSION:-}" ] || newer=(--newer-out "$STAGE_WORK/newer.syms")
  python3 -I "$HELPERS/libsystem_syms.py" "$STAGE" "$CLANG_PATH" "$STAGE_WORK/libsystem.syms" "$SRC" \
    --archs "$TBD_ARCHS" --macos "${PLAT_VERSION:-$SDK_VERSION}" ${newer[@]+"${newer[@]}"} --os "$PLAT_TBD_OS" --map-platform "$PLAT_MAP" \
    --exclude "$DATA/symbols/libsystem-exclude.txt" \
    --errors "$STAGE_WORK/libsystem.errors" --syscalls "$STAGE_WORK/syscalls.syms" ||
    die "libsystem_syms.py failed (the errors of clang are in $STAGE_WORK/libsystem.errors)"
  show_log "$STAGE_WORK/libsystem.errors"
  # the symbols that the scan does not find, those of the release (data/symbols/libsystem-extra.txt)
  syms_by_arch "$DATA/symbols/libsystem-extra.txt" >> "$STAGE_WORK/libsystem.syms"
}

# stubs_dnssd: libsystem_dnssd is part of libSystem: its header is not in the
# list of xnu or Libc, so it comes here with the other libraries of the full SDK
stubs_dnssd() {
  [ -f "$SRC/mDNSResponder/mDNSShared/dns_sd.h" ] ||
    die "mDNSResponder of this release has no mDNSShared/dns_sd.h"
  cp "$SRC/mDNSResponder/mDNSShared/dns_sd.h" "$STAGE_INC/"
  header_syms "$STAGE_WORK/dnssd.syms" "" dns_sd.h
  cat "$STAGE_WORK/dnssd.syms" >> "$STAGE_WORK/libsystem.syms"
}

# stubs_commoncrypto: CommonCrypto is part of libSystem too (Libsystem/requiredlibs
# lists commonCrypto).  The public headers are those of CommonCrypto/include; a
# declaration is a symbol of libSystem if the export list of the project
# (exports.exp-in) has it.  <availability.h> is <Availability.h> for the
# case-sensitive file systems of the hosts that build the SDK.
stubs_commoncrypto() {
  local cch ccn=
  mkdir -p "$STAGE_INC/CommonCrypto"
  for cch in "$SRC"/CommonCrypto/include/*.h; do
    sed 's/^#include <availability\.h>/#include <Availability.h>/' "$cch" > "$STAGE_INC/CommonCrypto/$(basename "$cch")"
    if grep -q '^#include <availability\.h>' "$cch"; then
      add_notice "$STAGE_INC/CommonCrypto/$(basename "$cch")" "the include of availability.h is written Availability.h"
    fi
    ccn="$ccn CommonCrypto/$(basename "$cch")"
  done
  # shellcheck disable=SC2086
  header_syms "$STAGE_WORK/commoncrypto.all" "" $ccn
  awk 'NR == FNR { e[$1] = 1; next } ($2 in e)' "$SRC/CommonCrypto/exports.exp-in" "$STAGE_WORK/commoncrypto.all" \
    > "$STAGE_WORK/commoncrypto.syms"
  require_lines "$STAGE_WORK/commoncrypto.syms" 40 "CommonCrypto has too few exported declarations"
  cat "$STAGE_WORK/commoncrypto.syms" >> "$STAGE_WORK/libsystem.syms"
}

# stubs_launchd: launchd's liblaunch (bootstrap_*, launch_*, vproc_*) is in
# libxpc, which libSystem re-exports (Libsystem/requiredlibs lists xpc).  The
# public headers are those of the Xcode project (ATTRIBUTES Public); its script
# xcscripts/liblaunch-postflight.sh moves bootstrap.h to servers/ and links
# bootstrap_defs.h to it.  A declaration is a symbol if liblaunch/*.c
# defines the function.  launchd-842.92.1 is the last published launchd and
# is in no release.json, so the manifests keep it as a fixed tag.
stubs_launchd() {
  mkdir -p "$STAGE_INC/servers"
  cp "$SRC/launchd/liblaunch/launch.h" "$SRC/launchd/liblaunch/vproc.h" "$STAGE_INC/"
  cp "$SRC/launchd/liblaunch/bootstrap.h" "$STAGE_INC/servers/"
  ln -sf bootstrap.h "$STAGE_INC/servers/bootstrap_defs.h"
  header_syms "$STAGE_WORK/launchd.all" "" launch.h vproc.h servers/bootstrap.h
  grep -ho '^[A-Za-z_][A-Za-z0-9_]*(' "$SRC"/launchd/liblaunch/*.c | sed 's/($//' | sort -u > "$STAGE_WORK/launchd.defs"
  awk 'NR == FNR { d["_" $1] = 1; next } ($2 in d)' "$STAGE_WORK/launchd.defs" "$STAGE_WORK/launchd.all" > "$STAGE_WORK/launchd.syms"
  require_lines "$STAGE_WORK/launchd.syms" 40 "liblaunch has too few declared and defined functions"
  cat "$STAGE_WORK/launchd.syms" >> "$STAGE_WORK/libsystem.syms"
}

# stubs_xpc: libxpc, which libSystem re-exports, has no open source.  The
# own xpc/xpc.h (data/headers, full SDK) declares what Apple's documentation
# and WebKit's XPCSPI.h name; data/symbols/libsystem-xpc.txt gives the
# source of every symbol, and the declarations of the header must be
# exactly the names of the list that came with the release (column 2; the scan leaves out
# the declarations of later releases).
stubs_xpc() {
  install_own_file usr/include/xpc/xpc.h
  header_syms "$STAGE_WORK/xpc.all" "" xpc/xpc.h
  release_symbols "$DATA/symbols/libsystem-xpc.txt" 2 > "$STAGE_WORK/xpc.list" ||
    die "data/symbols/libsystem-xpc.txt has bad lines"
  syms_for_archs "$STAGE_WORK/xpc.list" | sort > "$STAGE_WORK/xpc.syms"
  sort "$STAGE_WORK/xpc.all" | cmp -s - "$STAGE_WORK/xpc.syms" ||
    die "the declarations of xpc/xpc.h and data/symbols/libsystem-xpc.txt differ (see $STAGE_WORK/xpc.all)"
  cat "$STAGE_WORK/xpc.syms" >> "$STAGE_WORK/libsystem.syms"
}

# stubs_keymgr: libkeymgr (/usr/lib/system/libkeymgr.dylib, INSTALL_PATH of keymgr.xcodeproj) is a library of libSystem
# (Libsystem/optionallibs names it; the project links with -umbrella System), so its symbols are those of libSystem.B.tbd.
# The project has no export list: it exports what keymgr.c defines (the functions of keymgr.h, __keymgr_dwarf2_register_sections,
# __keymgr_initializer, and in the older tag the data __keymgr_global).  They are the .globl symbols of the assembler text of
# keymgr.c, compiled for each architecture.  Only the releases with Csu (macOS 10.9 to 10.15) have it in their manifest.  gcrt1.o of Csu calls __keymgr_dwarf2_register_sections.
stubs_keymgr() {
  local a
  in_manifest keymgr || return 0   # (not in the manifests of macOS 11.3 and later)
  echo "keymgr"
  for a in $TBD_ARCHS; do
    "$CLANG_PATH" -target "$(plat_target "$a" "$SDK_VERSION")" -isysroot "$STAGE" -I"$SRC/keymgr" -w -S -o "$STAGE_WORK/keymgr-$a.s" "$SRC/keymgr/keymgr.c" ||
      die "keymgr.c does not compile for $a"
    awk -v a="$a" '$1 == ".globl" { print a, $2 }' "$STAGE_WORK/keymgr-$a.s" >> "$STAGE_WORK/libsystem.syms"
    awk '$1 == ".globl"' "$STAGE_WORK/keymgr-$a.s" | grep __keymgr_dwarf2_register_sections > /dev/null ||
      die "keymgr.c does not define __keymgr_dwarf2_register_sections for $a"
  done
}

# csu_needed: does a deployment target from --min-deployment-target up to the release need
# one of the startup objects of Csu (crt1.10.6.o ...)?  Programs for 10.8 and later need none.
csu_needed() {
  # (the startup objects are for macOS targets below 10.8, and for iOS targets below 6.0 of --ios-version)
  [ "$PLATFORM" = macosx ] || [ -n "${IOS_VERSION:-}" ] || return 1
  python3 -I "$HELPERS/write_csu_objects.py" --min-target "$MIN_DEPLOYMENT_TARGET" ${IOS_VERSION:+--ios} --needed
}

# stubs_csu: the startup objects of Csu that a deployment target of the SDK needs (usr/lib/crt1.10.6.o, ...).
# clang adds -lcrt1.10.6.o for a program of a target below 10.8, and ld64 warns "Csu support file
# not found" if the SDK has none.  helpers/write_csu_objects.py has the rule and the build.
stubs_csu() {
  # (the objects depend on the minimum, which the step meta sets in SDKSettings.json; the step tarball checks)
  stage_mark_set csu-min-target "$MIN_DEPLOYMENT_TARGET"
  # a rerun with a higher minimum: the objects of the earlier run that are not needed now go
  # (meta lists the license of Csu only if usr/lib has startup objects)
  python3 -I "$HELPERS/write_csu_objects.py" --remove "$STAGE_LIB" --min-target "$MIN_DEPLOYMENT_TARGET" ${IOS_VERSION:+--ios} ||
    die "the startup objects of an earlier run could not be removed"
  csu_needed || return 0
  in_manifest Csu ||
    die "--min-deployment-target $MIN_DEPLOYMENT_TARGET needs the startup objects of Csu, which the manifest of macOS $SDK_VERSION does not have"
  echo "Csu"
  python3 -I "$HELPERS/write_csu_objects.py" "$SRC/Csu" "$STAGE_LIB" --min-target "$MIN_DEPLOYMENT_TARGET" \
    --archs "$TBD_ARCHS" --clang "$CLANG_PATH" --sysroot "$STAGE" ${IOS_VERSION:+--ios} || die "the startup objects of Csu could not be built"
}

# stubs_compiler_rt: the builtins of compiler-rt that libSystem has (128-bit
# integer division, __atomic_* ...), per architecture (data/symbols/compiler-rt.txt)
stubs_compiler_rt() {
  local a other="" arm=""
  rm -f "$STAGE_WORK/libgcc_s.syms"
  for a in $TBD_ARCHS; do
    case $a in armv*) arm="$arm $a";; *) other="$other $a";; esac
  done
  # 32-bit ARM has a list of its own (data/symbols/compiler-rt-arm.txt)
  [ -z "$other" ] || TBD_ARCHS=$other syms_by_arch "$DATA/symbols/compiler-rt.txt" >> "$STAGE_WORK/libsystem.syms"
  # (iOS 4.2 has the builtins in libgcc_s: apple_versioning.c, NOT_HERE_UNTIL_AFTER_4_3)
  local out=libsystem
  [ "${IOS_VERSION:-}" != 4.2 ] || out=libgcc_s
  [ -z "$arm" ] || TBD_ARCHS=$arm syms_by_arch "$DATA/symbols/compiler-rt-arm.txt" >> "$STAGE_WORK/$out.syms"
}

# stubs_libgcc_s: libgcc_s.1.tbd of iOS below 5.0, which has the compiler builtins and the SjLj unwinder there
# (clang links it by itself: -lgcc_s.1)
stubs_libgcc_s() {
  [ -s "$STAGE_WORK/libgcc_s.syms" ] || return 0
  echo "libgcc_s"
  mk_lib_tbd libgcc_s.1 "$STAGE_LIB/libgcc_s.1.tbd" "$STAGE_WORK/libgcc_s.syms"
}

# stubs_libunwind: the exported functions of libunwind that no header declares
# (data/symbols/libunwind.txt)
stubs_libunwind() {
  syms_by_arch "$DATA/symbols/libunwind.txt" >> "$STAGE_WORK/libsystem.syms"
}

# stubs_cut FILE: take out of the symbol list FILE ("ARCH SYMBOL" lines) what 32-bit ARM with SjLj exceptions
# (armv6, armv7, armv7s) lacks, what only macOS has (data/symbols/macos-only.txt), and for --ios-version what came
# after that version
stubs_cut() {
  case " $TBD_ARCHS " in
    *" armv6 "*|*" armv7 "*)
      # libunwind has only the functions of Unwind-sjlj.c there (libunwind-35.3: the other files are for ppc, i386
      # and x86_64), so the other unwinder names that the headers declare go
      # (__dyld_find_unwind_sections: dyld_priv.h and libdyldGlue.cpp have it under #if !__USING_SJLJ_EXCEPTIONS__)
      awk '!($1 ~ /^armv(6|7|7s)$/ && $2 ~ /^(___unw_|_unw_|__Unwind_|___register_frame|___deregister_frame|__dyld_find_unwind_sections$)/)' "$1" > "$1.f"
      mv "$1.f" "$1"
      # (iOS 4.2: they are in libgcc_s before iOS 5.0, libunwind-35.3, NOT_HERE_BEFORE_5_0)
      local out=$1
      [ "${IOS_VERSION:-}" != 4.2 ] || out=$STAGE_WORK/libgcc_s.syms
      TBD_ARCHS=$TBD_ARCHS syms_by_arch "$DATA/symbols/libunwind-sjlj.txt" >> "$out";;
  esac
  if [ "${PLATFORM:-macosx}" != macosx ]; then
    symbol_list "$DATA/symbols/macos-only.txt" > "$STAGE_WORK/macos-only.syms"
    awk 'NR == FNR { no[$1] = 1; next } !($2 in no)' "$STAGE_WORK/macos-only.syms" "$1" > "$1.f"
    mv "$1.f" "$1"
  fi
  [ -z "${IOS_VERSION:-}" ] || stubs_cut_newer "$1"
  [ ! -s "$STAGE_WORK/libgcc_s.syms" ] || stubs_cut_newer "$STAGE_WORK/libgcc_s.syms"
}

# stubs_cut_newer FILE: take out of the list FILE what came after --ios-version
stubs_cut_newer() {
  python3 -I "$HELPERS/cut_syms.py" "$1" --version "$IOS_VERSION" --newer "$STAGE_WORK/newer.syms" \
    --introduced "$DATA/symbols/ios-introduced.txt" || die "cut_syms.py failed"
}

# stubs_spi: the private symbols of libSystem that the sanitizer runtimes of
# compiler-rt need and those of the blocks runtime (data/symbols/libsystem-spi.txt),
# those of this release (the private headers of its projects declare them;
# spi_syms.py checks it)
stubs_spi() {
  python3 -I "$HELPERS/spi_syms.py" "$SRC" "$DATA/symbols/libsystem-spi.txt" "$STAGE_WORK/spi.syms" \
    --archs "$TBD_ARCHS" --macos "$SDK_VERSION" ||
    die "spi_syms.py failed: data/symbols/libsystem-spi.txt does not fit the sources"
  cat "$STAGE_WORK/spi.syms" >> "$STAGE_WORK/libsystem.syms"
}

# stubs_mach_vm: the mach_vm_* functions of libSystem on iOS, tvOS, watchOS and visionOS.  mach_vm.defs is private there
# (MIGS_PRIVATE_PLATFORMS in libsyscall/xcodescripts/mach_install_mig.sh), so mach/mach_vm.h of the SDK is an #error.
# The Libsyscall project builds the MIG routines and their C wrappers all the same (that libSystem exports them is chosen:
# docs/SOURCES.md).  The names come from the header that the script makes for Libsyscall itself.
stubs_mach_vm() {
  local priv=$STAGE/libsyscall/products/mig_hdr/local/include
  [ -f "$priv/mach/mach_vm.h" ] || die "there is no $priv/mach/mach_vm.h (mach_install_mig.sh of xnu, step headers)"
  header_syms "$STAGE_WORK/mach_vm.all" "-I$priv" mach/mach_vm.h
  awk '$2 ~ /^_mach_vm_/' "$STAGE_WORK/mach_vm.all" > "$STAGE_WORK/mach_vm.syms"
  require_lines "$STAGE_WORK/mach_vm.syms" 1 "the private mach/mach_vm.h of xnu declares no mach_vm_ function"
  cat "$STAGE_WORK/mach_vm.syms" >> "$STAGE_WORK/libsystem.syms"
}

# stubs_libsystem_tbd: libSystem.B.tbd and the links of the libraries that are
# part of libSystem
stubs_libsystem_tbd() {
  local n
  # (3000 symbols for each architecture of the release; iOS 4.2 has fewer: the builtins and the unwinder
  # are in libgcc_s, and much is newer than 4.2)
  local min=3000
  [ "${IOS_VERSION:-}" != 4.2 ] || min=2500
  # shellcheck disable=SC2086  # the words of TBD_ARCHS
  require_lines "$STAGE_WORK/libsystem.syms" $((min * $(set -- $TBD_ARCHS; echo $#))) \
    "libSystem has only $(wc -l < "$STAGE_WORK/libsystem.syms") symbols, something went wrong (see $STAGE_WORK/libsystem.errors)"
  mk_lib_tbd libSystem.B "$STAGE_LIB/libSystem.B.tbd" "$STAGE_WORK/libsystem.syms"
  for n in libSystem libc libm libpthread libdl libinfo libutil librpcsvc; do
    ln -sf libSystem.B.tbd "$STAGE_LIB/$n.tbd"
  done
}

# stubs_libresolv: libresolv (-lresolv): the project makes its stub from the
# headers, with TAPI's installapi: resolv.h, nameser.h, dns.h, dns_util.h and
# the extra header installapi.h of the project (OTHER_TAPI_FLAGS in
# libresolv/xcodescripts/libresolv.xcconfig, with -D__BIND_INSTALLAPI) and
# the Private header dns_private.h (libresolv.xcodeproj; it is not installed
# in the SDK, its names that are not hidden are exported);
# links.sh makes the link libresolv.tbd to libresolv.9.tbd
stubs_libresolv() {
  mkdir -p "$STAGE_WORK/resolv-extra"
  cp "$SRC/libresolv/dns_private.h" "$STAGE_WORK/resolv-extra/"
  # (installapi.h: libresolv of macOS 11 and later)
  local inst=
  if [ -f "$SRC/libresolv/installapi.h" ]; then cp "$SRC/libresolv/installapi.h" "$STAGE_WORK/resolv-extra/"; inst=installapi.h; fi
  header_syms "$STAGE_WORK/libresolv.syms" "-D__BIND_INSTALLAPI -I$STAGE_WORK/resolv-extra" \
    resolv.h nameser.h dns.h dns_util.h $inst dns_private.h
  # _res (__res) is defined in libSystem: "the main thread's __res_state should
  # come from libSystem to avoid breaking compatibility with older binaries"
  # (libresolv/res_state.c); it is in data/symbols/libsystem-extra.txt
  grep -v ' __res$' "$STAGE_WORK/libresolv.syms" > "$STAGE_WORK/libresolv.syms.f"
  mv "$STAGE_WORK/libresolv.syms.f" "$STAGE_WORK/libresolv.syms"
  mk_lib_tbd libresolv.9 "$STAGE_LIB/libresolv.9.tbd" "$STAGE_WORK/libresolv.syms"
  ln -sf libresolv.9.tbd "$STAGE_LIB/libresolv.tbd"
}

# stubs_libiconv: libiconv (-liconv; libstdc++ links against it); the symbols
# are those of data/symbols/libiconv.txt
stubs_libiconv() {
  local h f
  # the layout of libiconv differs between releases
  for h in iconv.h libcharset.h localcharset.h; do
    f=$(find "$SRC/libiconv" -name "$h" -path '*/citrus/*' -o -name "$h" -path '*/libcharset/*' | sort | head -n 1)
    [ -n "$f" ] || f=$(find "$SRC/libiconv" -name "$h" | sort | head -n 1)
    cp "$f" "$STAGE_INC/"
  done
  syms_for_archs "$DATA/symbols/libiconv.txt" > "$STAGE_WORK/libiconv.syms"
  echo "libiconv"
  mk_lib_tbd libiconv.2 "$STAGE_LIB/libiconv.2.tbd" "$STAGE_WORK/libiconv.syms"
  ln -sf libiconv.2.tbd "$STAGE_LIB/libiconv.tbd"
}
