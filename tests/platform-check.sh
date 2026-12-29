#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
#
# Experimental platforms: build the test programs for an iOS, tvOS, watchOS or xrOS SDK (make-open-sdk.sh --core --platform
# iphoneos, iphonesimulator, appletvos, appletvsimulator, watchos, watchsimulator, xros or xrsimulator) with clang and ld64.lld, and check the
# Mach-O files (no program is run: Linux cannot run them).
#
#   tests/platform-check.sh --sdk TARBALL|DIR --platform PLATFORM [--llvm LLVM_BIN_DIR] [--target 13.0] [--archs "arm64 x86_64"] [--ld-ARCH LD]
#
# --ld-ARCH: another linker for ARCH, such as ld64 of cctools-port.  It is needed for armv6, armv7, armv7s and armv7k, which
# ld64.lld does not support, and for arm64_32 (ld64.lld of LLVM 23.1.6 crashes there with an Objective-C program).
# An iPhoneOS 10.3 SDK is checked for armv7, armv7s (--target 6.0) and arm64 (7.0),
# an iPhoneOS 4.2 SDK for armv6 and armv7 (--target 4.2), its C++ programs with -stdlib=libstdc++ and C++98.
#
# Checks: C, C++ and Objective-C programs, at -O0 and -O2, link against /usr/lib/libSystem.B.dylib and /usr/lib/libc++.1.dylib (iOS 4.2: libstdc++.6.dylib); the load command
# LC_BUILD_VERSION has the platform of mach-o/loader.h (PLATFORM_IOS 2, PLATFORM_IOSSIMULATOR 7, PLATFORM_TVOS 3, PLATFORM_TVOSSIMULATOR 8, PLATFORM_WATCHOS 4,
# PLATFORM_WATCHOSSIMULATOR 9, PLATFORM_XROS 11, PLATFORM_XROSSIMULATOR 12), the minimum version and the SDK version;
# the CPU type; mach/mach_vm.h is an #error, and ios_mach_vm.c, which declares mach_vm_* functions itself, links;
# libSystem.B.tbd of iOS 4.2 and 10.3 has none of the newer mach_vm_* functions and no os_unfair_recursive_lock_* function,
# that of 26.x has mach_vm_page_range_query and os_unfair_recursive_lock_unlock, and recursive_lock.c links (26.x only);
# for the 32-bit architectures the ILP32 layout of the types (ios_ilp32.c); a function that the platform prohibits
# (system() of Libc: __IOS_PROHIBITED, __WATCHOS_PROHIBITED; for xrOS pthread_jit_write_freeze_callbacks_np with
# __API_UNAVAILABLE(visionos)) is an error, for tvOS and watchOS also fork().  ios_unwind.cpp throws through a C
# frame with a cleanup (ios_unwind_c.c).  The Objective-C program links
# /usr/lib/libobjc.A.dylib with -lobjc.
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
PROG=$HERE/programs
SDKARG=; PLAT=; LLVM=; MIN=; ARCHS_ARG=
# shellcheck disable=SC2034  # (read with eval)
{ LD_arm64_32=; LD_armv6=; LD_armv7=; LD_armv7s=; LD_armv7k=; LD_arm64=; LD_x86_64=; }
while [ $# -gt 0 ]; do
  case $1 in
    --sdk) SDKARG=$2; shift 2;;
    --platform) PLAT=$2; shift 2;;
    --llvm) LLVM=$2; shift 2;;
    --target) MIN=$2; shift 2;;
    --archs) ARCHS_ARG=$2; shift 2;;
    --ld-arm64_32|--ld-armv6|--ld-armv7|--ld-armv7s|--ld-armv7k|--ld-arm64|--ld-x86_64) eval "LD_${1#--ld-}=\$2"; shift 2;;
    *) echo "platform-check.sh: unknown option $1" >&2; exit 2;;
  esac
done
[ -n "$SDKARG" ] && [ -n "$PLAT" ] || { echo "usage: platform-check.sh --sdk TARBALL|DIR --platform iphoneos|iphonesimulator [--llvm DIR]" >&2; exit 2; }
if [ -n "$LLVM" ]; then PATH=$LLVM:$PATH; fi
# ARCHS, the OS of the triple, the environment suffix, the platform number, the default target, the name in a message
# of clang, the value of TARGET_OS_* that the program expects
case $PLAT in
  iphoneos) ARCHS="arm64"; OS=ios; SUFFIX=; WANT=2; DEF=13.0; NAME=iOS; EXPECT=TARGET_OS_IOS;;
  iphonesimulator) ARCHS="arm64 x86_64"; OS=ios; SUFFIX=-simulator; WANT=7; DEF=13.0; NAME=iOS; EXPECT=TARGET_OS_IOS;;
  appletvos) ARCHS="arm64"; OS=tvos; SUFFIX=; WANT=3; DEF=13.0; NAME=tvOS; EXPECT=TARGET_OS_TV;;
  appletvsimulator) ARCHS="arm64 x86_64"; OS=tvos; SUFFIX=-simulator; WANT=8; DEF=13.0; NAME=tvOS; EXPECT=TARGET_OS_TV;;
  watchos) ARCHS="arm64_32 arm64 armv7k"; OS=watchos; SUFFIX=; WANT=4; DEF=7.0; NAME=watchOS; EXPECT=TARGET_OS_WATCH;;
  watchsimulator) ARCHS="arm64 x86_64"; OS=watchos; SUFFIX=-simulator; WANT=9; DEF=7.0; NAME=watchOS; EXPECT=TARGET_OS_WATCH;;
  xros) ARCHS="arm64"; OS=xros; SUFFIX=; WANT=11; DEF=1.0; NAME=visionOS; EXPECT=TARGET_OS_VISION;;
  xrsimulator) ARCHS="arm64 x86_64"; OS=xros; SUFFIX=-simulator; WANT=12; DEF=1.0; NAME=visionOS; EXPECT=TARGET_OS_VISION;;
  *) echo "platform-check.sh: platform iphoneos, iphonesimulator, appletvos, appletvsimulator, watchos, watchsimulator, xros or xrsimulator" >&2; exit 2;;
esac
OTOOL=$(command -v llvm-otool) || { echo "platform-check.sh: llvm-otool not found" >&2; exit 2; }
NM=$(command -v llvm-nm) || { echo "platform-check.sh: llvm-nm not found" >&2; exit 2; }
LLD=$(command -v ld64.lld) || { echo "platform-check.sh: ld64.lld not found" >&2; exit 2; }
WORK=$(mktemp -d "${TMPDIR:-/tmp}/platform-check.XXXXXX")
trap 'rm -rf "$WORK"' EXIT
if [ -f "$SDKARG" ]; then
  mkdir "$WORK/sdk" && tar -xf "$SDKARG" -C "$WORK/sdk" || exit 1
  SDK=$(echo "$WORK"/sdk/*.sdk)
else
  SDK=$SDKARG
fi
CXXLIB=libc++.1; CXXFLAGS_LIB=; CXXPROGS="ios_cxx.cpp ios_features.cpp"
# (iOS 12.0: not in the SDKs of iOS 4.2 and 10.3)
LOCKPROG=recursive_lock.c
case $(basename "$SDK") in
  iPhoneOS4.*) ARCHS="armv6 armv7"; DEF=4.2; CXXLIB=libstdc++.6; CXXFLAGS_LIB="-stdlib=libstdc++ -std=gnu++98"; CXXPROGS="cxx_libstdcxx.cpp ios_cxx98.cpp"; LOCKPROG=;;
  iPhoneOS10.*) ARCHS="armv7 armv7s arm64"; DEF=6.0; LOCKPROG=;;
esac
[ -n "$MIN" ] || MIN=$DEF
BASE=$MIN
[ -z "$ARCHS_ARG" ] || ARCHS=$ARCHS_ARG
fail=0
ok() { echo "ok:   $*"; }
bad() { echo "FAIL: $*"; fail=1; }

# the mach_vm_* and os_unfair_recursive_lock_* functions that came after iOS 10.3 (data/symbols/ios-introduced.txt)
# are not in the stubs of iOS 4.2 and 10.3; those of 26.x have at least one of each
TBD=$SDK/usr/lib/libSystem.B.tbd
newer=$(awk '$1 ~ /^(_mach_vm_|_os_unfair_recursive_lock_)/ { print $1 }' "$HERE/../data/symbols/ios-introduced.txt")
if [ ! -f "$TBD" ] || [ -z "$newer" ]; then
  bad "no $TBD, or no newer name in data/symbols/ios-introduced.txt"
else
  case $(basename "$SDK") in
    iPhoneOS4.*|iPhoneOS10.*)
      for s in $newer; do
        if grep -qwF "$s" "$TBD"; then bad "libSystem.B.tbd has $s"; else ok "libSystem.B.tbd has no $s"; fi
      done;;
    *)
      for s in _mach_vm_page_range_query _os_unfair_recursive_lock_unlock; do
        if grep -qwF "$s" "$TBD"; then ok "libSystem.B.tbd has $s"; else bad "libSystem.B.tbd has no $s"; fi
      done;;
  esac
fi

for arch in $ARCHS; do
  # arm64 came with iOS 7 (LLVM, Triple.cpp, getiOSVersion)
  MIN=$BASE; if [ "$OS:$arch$SUFFIX" = ios:arm64 ] && [ "${MIN%%.*}" -lt 7 ]; then MIN=7.0; fi
  # clang raises the target of arm64 simulators to iOS 14.0 (clang, Darwin.cpp: the first arm64 simulator release)
  EXP=$MIN; if [ "$OS" != watchos ] && [ "$OS" != xros ] && [ "$arch" = arm64 ] && [ -n "$SUFFIX" ] && [ "${MIN%%.*}" -lt 14 ]; then EXP=14.0; fi
  # the arm64 watches start at watchOS 26.0 (clang raises the target)
  if [ "$OS" = watchos ] && [ "$arch" = arm64 ] && [ -z "$SUFFIX" ] && [ "${MIN%%.*}" -lt 26 ]; then EXP=26.0; fi
  T=$arch-apple-$OS$MIN$SUFFIX
  eval "ld=\$LD_$arch"
  [ -n "$ld" ] || ld=$LLD
  vmin=
  # the linkers write the older load command for the 32-bit iOS targets and for arm64 below iOS 12, LC_BUILD_VERSION
  # for armv7k
  case $OS:$arch$SUFFIX in ios:armv*) vmin=1;; ios:arm64) [ "${MIN%%.*}" -ge 12 ] || vmin=1;; esac
  for prog in ios_c.c ios_mach_vm.c $LOCKPROG $CXXPROGS objc.m ios_unwind.cpp; do for opt in -O0 -O2; do
    out=$WORK/$arch-${prog%.*}$opt
    cc=clang; [ "${prog##*.}" = cpp ] && cc="clang++ $CXXFLAGS_LIB"
    objc=; [ "${prog##*.}" = m ] && objc="-fobjc-exceptions -lobjc"
    if [ "$prog" = ios_unwind.cpp ]; then
      # the C frame with a cleanup, between the throw and the catch
      objc=$WORK/$arch-unwind_c$opt.o
      if ! clang --target="$T" -isysroot "$SDK" -fexceptions "$opt" -c "$PROG/ios_unwind_c.c" -o "$objc" 2> "$out.err"; then
        bad "$arch ios_unwind_c.c $opt: build failed"; cat "$out.err"; continue
      fi
    fi
    # shellcheck disable=SC2086
    if ! $cc --target="$T" -isysroot "$SDK" -fuse-ld="$ld" -mlinker-version=800 -fblocks "$opt" -DEXPECT_TARGET=$EXPECT -Werror=incompatible-sysroot -Werror=implicit-function-declaration "$PROG/$prog" $objc -o "$out" 2> "$out.err"; then
      bad "$arch $prog $opt: build failed"; cat "$out.err"; continue
    fi
    ok "$arch $prog $opt built ($T)"
    if [ -n "$vmin" ]; then
      lc=LC_VERSION_MIN_IPHONEOS
      bv=$("$OTOOL" -l "$out" | awk -v lc="$lc" '$1 == "cmd" { f = ($2 == lc) } f && ($1 == "version" || $1 == "sdk") { printf "%s %s ", $1, $2 }')
      case $bv in
        "version $EXP sdk "*) ok "$arch $prog: $lc, $bv";;
        *) bad "$arch $prog: $lc: $bv";;
      esac
    else
      bv=$("$OTOOL" -l "$out" | awk '/cmd LC_BUILD_VERSION/ { f = 1 } f && /platform|minos|sdk/ { printf "%s ", $0 } f && /ntools/ { exit }')
      case $bv in
        *"platform $WANT "*"minos $EXP"*) ok "$arch $prog: platform $WANT, minos $EXP ($(echo "$bv" | tr -s ' '))";;
        *) bad "$arch $prog: LC_BUILD_VERSION: $bv";;
      esac
    fi
    hdr=$("$OTOOL" -hv "$out" | awk '/MH_MAGIC/ { print $2, $3 }')
    case $arch:$hdr in
      armv6:"ARM V6"|armv7:"ARM V7"|armv7s:"ARM V7S"|armv7k:"ARM V7K"|arm64_32:"ARM64_32 V8"|arm64:"ARM64 ALL"|x86_64:"X86_64 ALL") ok "$arch $prog: CPU type/subtype $hdr";;
      *) bad "$arch $prog: CPU type/subtype: $hdr";;
    esac
    libs=$("$OTOOL" -L "$out" | tail -n +2 | awk '{ print $1 }' | tr '\n' ' ')
    case $libs in *"/usr/lib/libSystem.B.dylib"*) ok "$arch $prog links /usr/lib/libSystem.B.dylib";; *) bad "$arch $prog: libs: $libs";; esac
    if [ "${prog##*.}" = m ]; then
      case $libs in *"/usr/lib/libobjc.A.dylib"*) ok "$arch $prog links /usr/lib/libobjc.A.dylib";; *) bad "$arch $prog: libs: $libs";; esac
    fi
    case $arch:$prog in
      armv7k:ios_unwind.cpp) ;;
      armv6:ios_unwind.cpp|armv7*:ios_unwind.cpp)
        # armv6, armv7 and armv7s unwind with setjmp and longjmp (SjLj)
        syms=$("$NM" -u "$out")
        miss=
        for s in __Unwind_SjLj_Register __Unwind_SjLj_Resume ___gcc_personality_sj0 ___gxx_personality_sj0; do
          case $syms in *"$s"*) ;; *) miss="$miss $s";; esac
        done
        if [ -z "$miss" ]; then ok "$arch $prog $opt imports the SjLj functions"; else bad "$arch $prog $opt: no$miss"; fi;;
    esac
    if [ "${prog##*.}" = cpp ]; then
      case $libs in *"/usr/lib/$CXXLIB.dylib"*) ok "$arch $prog links /usr/lib/$CXXLIB.dylib";; *) bad "$arch $prog: libs: $libs";; esac
    fi
  done; done
  if [ "$arch" = arm64_32 ] || [ "${arch#armv}" != "$arch" ]; then
    if clang --target="$T" -isysroot "$SDK" -fsyntax-only "$PROG/ios_ilp32.c" 2> "$WORK/ilp32.err"; then
      ok "$arch ios_ilp32.c: the types and structs of the headers are ILP32"
    else
      bad "$arch ios_ilp32.c"; cat "$WORK/ilp32.err"
    fi
  fi
  # mach/mach_vm.h is the #error of xnu (the functions are in libSystem: ios_mach_vm.c)
  if clang --target="$T" -isysroot "$SDK" -fsyntax-only -DINCLUDE_MACH_VM_H "$PROG/ios_mach_vm.c" 2> "$WORK/mach_vm.err"; then
    bad "$arch mach/mach_vm.h: compiled, it should be an #error"
  elif grep -qF 'mach_vm.h unsupported.' "$WORK/mach_vm.err"; then
    ok "$arch mach/mach_vm.h is an #error"
  else
    bad "$arch mach/mach_vm.h failed for another reason"; cat "$WORK/mach_vm.err"
  fi
  # a function that the platform prohibits is an error for the target ...
  if clang --target="$T" -isysroot "$SDK" -fsyntax-only "$PROG/ios_prohibited.c" 2> "$WORK/prohibited.err"; then
    bad "$arch ios_prohibited.c: compiled, the function should be unavailable on $NAME"
  elif grep -q "is unavailable: not available on $NAME" "$WORK/prohibited.err"; then
    ok "$arch the prohibited function is unavailable on $NAME ($(grep -m1 error: "$WORK/prohibited.err" | sed 's/.*error: //'))"
  else
    bad "$arch ios_prohibited.c failed for another reason"; cat "$WORK/prohibited.err"
  fi
  if [ "$OS" = tvos ] || [ "$OS" = watchos ]; then
    if clang --target="$T" -isysroot "$SDK" -fsyntax-only -DPROHIBITED_FORK "$PROG/ios_prohibited.c" 2> "$WORK/fork.err"; then
      bad "$arch fork(): compiled, it should be unavailable on $NAME"
    elif grep -q "'fork' is unavailable: not available on $NAME" "$WORK/fork.err"; then
      ok "$arch fork() is unavailable on $NAME"
    else
      bad "$arch fork() failed for another reason"; cat "$WORK/fork.err"
    fi
  fi
done
# ... and not for macOS (the same header, the same SDK files: the test of the macOS side needs a macOS SDK; skipped)
[ "$fail" = 0 ] && echo "platform-check.sh: all checks passed (nothing was run: the programs are Mach-O files for iOS)"
exit "$fail"
