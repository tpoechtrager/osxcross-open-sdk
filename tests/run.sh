#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
#
# Build the test programs of tests/programs with an SDK of make-open-sdk.sh, for
# x86_64 and arm64, and (if asked) run them on a Mac.
#
#   tests/run.sh --sdk SDK [--osxcross DIR] [--llvm LLVM_BIN_DIR] [options]
#       with the compilers of OSXCross. SDK (a tarball of make-open-sdk.sh or an SDK directory) is always
#       the SDK that is tested; it is selected with SDKROOT.
#       Without --osxcross, OSXCross is cloned (OSXCROSS_GIT, OSXCROSS_REF: github.com/tpoechtrager/osxcross,
#       master) and built; the target is kept in build/osxcross of this repository for the next run.
#       With --osxcross, DIR is an OSXCross target, or a checkout of OSXCross (e.g. ~/dev/osxcross) whose
#       target/ is used if it is built; else a target is built from `git archive` of the checkout.
#       The triple comes from the osxcross-conf of the target, not from the PATH. The wrapper needs a clang:
#       the one in LLVM_BIN_DIR or in the PATH.
#   tests/run.sh --without-osxcross --sdk SDK --llvm LLVM_BIN_DIR [options]
#       with clang and ld64.lld of LLVM directly
# Options:
#   --out DIR       where the programs go (default: a new directory in $TMPDIR; deleted at the end
#                   unless --keep or something failed)
#   --keep          keep the programs
#   --core          the SDK is a --core SDK: only the programs that it supports
#   --arch "A B"    architectures (default: those of the SDK: x86_64 arm64, and i386 x86_64 for macOS 10.9 to 10.13).
#                   i386 needs an OSXCross of the flavor stable or latest (cctools ld64 with libtapi): the target lists it in
#                   OSXCROSS_SUPPORTED_ARCHS. With the llvm flavor (ld64.lld) and with --without-osxcross it is left out
#                   with a note, or refused if --arch names it
#   --ssh HOST      copy the programs of the architecture of HOST to ~/open-sdk-tests/tests.PID there,
#                   run them, and delete the directory (the host is a Mac; it needs nothing installed).
#                   The i386 programs are run too if the Mac runs the built i386 `hello`; a program that
#                   asks for a newer macOS than the Mac has is skipped.
#   --flavor NAME   build OSXCross with this flavor, llvm or stable, also if the checkout has a target
#   --gcc           also build with the GCC of the OSXCross (not --without-osxcross; C and C++ programs)
#   --target VERSION  the deployment target (default: the lowest one of the SDK; "release": the release of the SDK).
#                   The programs that need a higher target (libc++ needs 10.7) are left out
#
# The deployment target is the lowest one of the SDK (SDKSettings.json: 10.6 for macOS 10.9 to 10.15 up to 11.0).
# A link that prints "Csu support file ... not found" (the startup objects of an SDK for a target below 10.8) fails,
# and so does a program whose load command names another target (arm64: 11.0 at least).
# The exit status is 0 if every program built (and ran, with --ssh; then at least one must run and
# the connection must work).
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=$(cd "$HERE/.." && pwd)
PROG=$HERE/programs
# shellcheck source=tests/lib/osxcross.sh
. "$HERE/lib/osxcross.sh"
MODE=osxcross; TARGET_DIR=; SDKARG=; LLVM=; OUT=; KEEP=0; CORE=0; ARCHS=; SSH=; GCC=0; FLAVOR=; TARGET=

while [ $# -gt 0 ]; do
  case $1 in
    --osxcross) TARGET_DIR=$2; shift 2;;
    --without-osxcross) MODE=llvm; shift;;
    --sdk) SDKARG=$2; shift 2;;
    --flavor) FLAVOR=$2; shift 2;;
    --llvm) LLVM=$2; shift 2;;
    --out) OUT=$2; shift 2;;
    --keep) KEEP=1; shift;;
    --core) CORE=1; shift;;
    --arch) ARCHS=$2; shift 2;;
    --ssh) SSH=$2; shift 2;;
    --gcc) GCC=1; shift;;
    --target) TARGET=$2; shift 2;;
    -h|--help) awk 'NR >= 3 { if ($0 !~ /^#/) exit; sub(/^# ?/, ""); print }' "$0"; exit 0;;
    *) echo "run.sh: unknown option $1" >&2; exit 2;;
  esac
done
if [ "$MODE" = llvm ]; then
  [ -z "$TARGET_DIR" ] || { echo "run.sh: --osxcross and --without-osxcross exclude each other" >&2; exit 2; }
  [ -n "$SDKARG" ] && [ -n "$LLVM" ] || { echo "run.sh: --without-osxcross needs --sdk and --llvm" >&2; exit 2; }
else
  [ -n "$SDKARG" ] || { echo "run.sh: --sdk SDK is needed: the SDK to test (see --help)" >&2; exit 2; }
fi
case $FLAVOR in ''|llvm|stable) ;; *) echo "run.sh: --flavor is llvm or stable" >&2; exit 2;; esac

if [ -z "$OUT" ]; then
  OUT=$(mktemp -d "${TMPDIR:-/tmp}/open-sdk-programs.XXXXXX") || exit 2
  # (kept if something failed: the logs and programs of the failures)
  [ "$KEEP" = 1 ] || trap 'if [ $? = 0 ]; then rm -rf "$OUT"; else echo "run.sh: kept $OUT" >&2; fi' EXIT
else
  mkdir -p "$OUT"
fi

SDKVER=; SDKROOT_ENV=
# version_ge A B: A (MAJOR.MINOR) is not lower than B
version_ge() { [ "$(printf '%s\n%s\n' "$2" "$1" | sort -t. -k1,1n -k2,2n | head -n 1)" = "$2" ]; }
if [ "$MODE" = osxcross ]; then
  if [ -z "$LLVM" ]; then
    c=$(command -v clang) && LLVM=$(dirname "$c")
  fi
  [ -n "$LLVM" ] || { echo "run.sh: no clang in the PATH; give --llvm" >&2; exit 2; }
  LLVM=$(cd "$LLVM" && pwd) || exit 2
  # the target: the one of --osxcross, or one built from the checkout of --osxcross or from a clone
  if [ -n "$TARGET_DIR" ] && [ -z "$FLAVOR" ] && t=$(osxcross_target "$TARGET_DIR"); then
    TARGET_DIR=$t
  else
    src=
    if [ -n "$TARGET_DIR" ]; then
      [ -f "$TARGET_DIR/build.sh" ] || { echo "run.sh: $TARGET_DIR is neither an OSXCross target nor a checkout" >&2; exit 2; }
      src=$(cd "$TARGET_DIR" && pwd)
    fi
    echo "building OSXCross (log $OUT/osxcross.log)"
    TARGET_DIR=$(osxcross_build "$src" "$REPO/build/osxcross" "$SDKARG" "${FLAVOR:-llvm}" "$LLVM" "$OUT/osxcross.log") || exit 2
  fi
  # the configuration of this OSXCross; a clean environment, so that an OSXCross of the PATH does not matter
  osxcross_conf "$TARGET_DIR" || exit 2
  osxcross_check_tapi "$TARGET_DIR" || exit 2
  DARWIN=$OSXCROSS_TARGET
  # the SDK of --sdk, selected with SDKROOT (OSXCross takes it before the SDK of the target)
  sdk_select "$SDKARG" "$OUT/sdk" || exit 2
  SDKDIR=$SDK; SDKROOT_ENV="SDKROOT=$SDK"
  echo "OSXCross: $TARGET_DIR; SDK: $SDKDIR"
else
  [ -d "$LLVM" ] || { echo "run.sh: --llvm must be a directory" >&2; exit 2; }
  LLVM=$(cd "$LLVM" && pwd)
  if [ -d "$SDKARG" ]; then
    SDKDIR=$(cd "$SDKARG" && pwd)
  else
    sdk_select "$SDKARG" "$OUT/sdk" || exit 2
    SDKDIR=$SDK
  fi
fi
SDKVER=$(sed -n 's/.*"Version": "\([^"]*\)".*/\1/p' "$SDKDIR/SDKSettings.json" | head -n 1)
[ -f "$SDKDIR/OpenSDK.json" ] && grep -q '"variant": "core"' "$SDKDIR/OpenSDK.json" && CORE=1
DEPTARGET=$(sdk_min_target "$SDKDIR")
[ -n "$DEPTARGET" ] || DEPTARGET=11.0
case $TARGET in
  "") ;;
  release) DEPTARGET=$SDKVER;;
  [0-9]*.[0-9]*) DEPTARGET=$TARGET;;
  *) echo "run.sh: --target expects a version like 10.9 or release, not '$TARGET'" >&2; exit 2;;
esac
echo "deployment target: $DEPTARGET"
# the architectures: those of the SDK, as far as the compilers can build for them
asked=$ARCHS
[ -n "$ARCHS" ] || ARCHS=$(sdk_archs "$SDKDIR")
keep=
for a in $ARCHS; do
  if [ "$a" = i386 ]; then
    if [ "$MODE" = llvm ] || ! osxcross_has_arch "$TARGET_DIR" i386; then
      if [ -n "$asked" ]; then
        echo "run.sh: i386 needs an OSXCross of the flavor stable or latest (cctools ld64 with libtapi); this one does not list it in OSXCROSS_SUPPORTED_ARCHS, and clang with ld64.lld cannot link it" >&2
        exit 2
      fi
      echo "run.sh: note: i386 is left out: it needs an OSXCross of the flavor stable or latest (the llvm flavor links with ld64.lld, which cannot link i386)"
      continue
    fi
  fi
  keep="$keep $a"
done
ARCHS=${keep# }
[ -n "$ARCHS" ] || { echo "run.sh: no architecture to build for" >&2; exit 2; }

# cc ARCH LANG(c|c++|objc) FLAGS... -- SOURCE OUTPUT LIBS...  (compile and link one program)
build() {
  local arch=$1 lang=$2 flags=$3 src=$4 out=$5 libs=$6 cc
  if [ "$MODE" = osxcross ]; then
    case $lang in
      c|objc) cc=$arch-apple-$DARWIN-clang;;
      c++) cc=$arch-apple-$DARWIN-clang++;;
    esac
    # shellcheck disable=SC2086
    env -i HOME="$HOME" PATH="$TARGET_DIR/bin:$LLVM:/usr/bin:/bin" MACOSX_DEPLOYMENT_TARGET=$DEPTARGET $SDKROOT_ENV "$cc" $flags -O1 -w -o "$out" "$src" $libs
  else
    case $lang in c++) cc=$LLVM/clang++;; *) cc=$LLVM/clang;; esac
    # shellcheck disable=SC2086
    env -i HOME="$HOME" PATH="$LLVM:/usr/bin:/bin" "$cc" -target "$arch-apple-macos$DEPTARGET" -isysroot "$SDKDIR" \
      -fuse-ld=lld $flags -O1 -w -o "$out" "$src" $libs
  fi
}

total=0; failed=0; ran=0; runfailed=0; sshfailed=0
# name file lang flags libs variant(core|full) since(first release that has it, or -) not-for-arch(i386 or -)
# target(lowest deployment target that the program builds for, or -: libc++ needs 10.7, the atomic library calls 10.9, the libcalls __exp10 and __sincos_stret 10.9 (LLVM does not emit them below),
# @autoreleasepool the Objective-C runtime of 10.7, ARC the libarclite of the toolchain below 10.11)
PROGRAMS="
hello       hello.c       c    -                          -                                     core   -  -  -
posix       posix.c       c    -                          -                                     core   -  -  -
cxx17       cxx.cpp       c++  -std=c++17,-stdlib=libc++                 -                                     core   -  -  10.7
cxx23       cxx.cpp       c++  -std=c++23,-stdlib=libc++                 -                                     core   -  -  10.7
libstdcxx   cxx_libstdcxx.cpp c++ -stdlib=libstdc++,-std=c++98 -                                   core   -  -  -
opnew       opnew.cpp     c++  -stdlib=libc++             -                                     core   -  -  10.7
opnew_libstdcxx opnew.cpp c++  -stdlib=libstdc++,-std=c++98 -                                   core   -  -  -
avail       avail.c       c    -                          -                                     core   11.0  -  -
avail2      avail2.c      c    -                          -                                     core   -  -  -
resolv      resolv.c      c    -                          -lresolv                              core   -  -  -
ext         ext.c         c    -                          -lz,-lbz2,-lexpat,-lffi,-ledit,-lxml2 full   -  -  -
ext2        ext2.c        c    -                          -lutil,-lpcap,-larchive,-lpam,-lxslt,-lexslt,-lcurl,-lxml2 full   -  -  -
ext3        ext3.c        c    -                          -lncurses,-lpanel,-lform,-lmenu,-lsqlite3 full   -  -  -
pcap        pcap.c        c    -                          -lpcap                                full   -  -  -
lzma        lzma.c        c    -                          -llzma                                full   -  -  -
objc        objc.m        objc -                          -lobjc                                full   -  -  10.7
objcprop    objcprop.mm   objc -                          -lobjc,-lc++                          full   -  -  10.8
arc         arc.m         objc -fobjc-arc                 -lobjc                                full   -  -  10.11
foundation  foundation.c  c    -                          -framework,Foundation                 full   -  -  -
fw_cf       fw_cf.c       c    -                          -framework,CoreFoundation             full   -  -  -
fw_cf_new   fw_cf_new.c   c    -                          -framework,CoreFoundation             full   11.0  -  -
fw_cf_typed fw_cf_typed.c c    -                          -framework,CoreFoundation             full   -  -  -
fw_cf_typedxx fw_cf_typed.c c++ -xc++                      -framework,CoreFoundation             full   -  -  -
fw_doc_new  fw_doc_new.c  c    -                          -framework,CoreFoundation,-framework,CoreGraphics,-framework,CoreServices,-framework,AudioToolbox full   -  -  -
fw_media    fw_media.c    c    -                          -framework,CoreFoundation,-framework,AVFoundation,-framework,CoreMedia,-framework,ImageIO,-framework,Vision,-framework,MetalKit full   -  -  -
fw_domains  fw_domains.c  c    -                          -framework,CoreFoundation,-framework,CoreMIDI,-framework,CoreBluetooth,-framework,ScreenCaptureKit,-framework,UserNotifications,-framework,CoreLocation,-framework,LocalAuthentication,-framework,ServiceManagement full   12.3  -  -
fw_misc     fw_misc.c     c    -                          -framework,CoreFoundation,-framework,DiskArbitration,-framework,SystemConfiguration,-framework,IOKit full   -  -  -
fw_sec      fw_sec.c      c    -                          -framework,CoreFoundation,-framework,Security full   -  -  -
fw_objc     fw_objc.m     objc -                          -framework,CoreFoundation,-lobjc      full   -  -  -
fw_carbon   fw_carbon.c   c    -                          -framework,CoreFoundation,-framework,Carbon full   -  -  -
fw_doc_more fw_doc_more.c c    -                          -framework,CoreFoundation,-framework,WebKit,-framework,OpenDirectory full   -  -  -
fw_uti      fw_uti.c      c    -                          -framework,CoreFoundation,-framework,UniformTypeIdentifiers full   11.0  -  -
fpclassify  fpclassify.c  c    -                          -                                     core   -  -  -
fpclassifyxx fpclassify.c c++  -xc++                      -                                     core   -  -  -
libcalls    libcalls.c    c    -                          -                                     core   -  -  10.9
compiler_rt compiler_rt.c c    -nodefaultlibs             -lSystem                              core   -  i386  10.9
libunwind_ext libunwind_ext.c c -                         -                                     core   11.0  -  -
ldt         ldt.c         c    -                          -                                     core   -  -  -
oslog       oslog.c       c    -                          -                                     core   10.14  -  -
oslogcxx    oslog.c       c++  -xc++                      -                                     core   10.14  -  -
commoncrypto commoncrypto.c c  -                          -                                     full   -  -  -
launchd     launchd.c     c    -                          -                                     full   -  -  -
xpc_session  xpc_session.c c   -                          -                                     full   14.0  -  -
readline    readline.c    c    -                          -lreadline                            full   -  -  -
iopm        iopm.c        c    -                          -framework,CoreFoundation,-framework,IOKit full   -  -  -
iokit_families iokit_families.c c -                       -framework,CoreFoundation,-framework,IOKit full   -  -  -
iokit_usb    iokit_usb.c   c    -                          -framework,CoreFoundation,-framework,IOKit full   -  -  -
iokit_userserver iokit_userserver.c c -                     -framework,CoreFoundation,-framework,IOKit full   12.0  -  -
darwin      darwin.c      c    -                          -                                     core   10.12  -  -
dispatch    dispatch.c    c    -                          -                                     core   10.10  -  -
recursive_lock recursive_lock.c c -                       -                                     core   10.14  -  -
sysdir      sysdir.c      c    -                          -                                     core   10.12  -  -
sysdirxx    sysdir.c      c++  -xc++                      -                                     core   10.12  -  -
iconv       iconv.c       c    -                          -liconv                               core   -  -  -
cggeometry  cggeometry.c  c    -                          -framework,CoreFoundation,-framework,CoreGraphics full   -  -  -
cggeometryxx cggeometry.c c++  -xc++                      -framework,CoreFoundation,-framework,CoreGraphics full   -  -  -
cggeometry_objc cggeometry.m objc -                       -framework,CoreFoundation,-framework,CoreGraphics,-lobjc full   -  -  -
cgaffinetransform cgaffinetransform.c c -                 -framework,CoreFoundation,-framework,CoreGraphics full   -  -  -
cgaffinetransformxx cgaffinetransform.c c++ -xc++         -framework,CoreFoundation,-framework,CoreGraphics full   -  -  -
cgaffinetransform_objc cgaffinetransform.m objc -         -framework,CoreFoundation,-framework,CoreGraphics,-lobjc full   -  -  -
fsevents    fsevents.c    c    -                          -framework,CoreServices,-framework,CoreFoundation full   -  -  -
xpc_conn    xpc_conn.c    c    -                          -                                     full   -  -  -
opengl      opengl.c      c    -                          -framework,OpenGL                     full   -  -  -
"

built=
for arch in $ARCHS; do
  while read -r name file lang flags libs variant since notarch target; do
    [ -n "$name" ] || continue
    # (release of the SDK that first has what the program uses: the sources of macOS 10.9 to 10.15 do not have the
    # dynamic FDE functions of libunwind and __availability_version_check, os/log.h is there from 10.14 (its
    # functions have sources from that release), those of 10.14 and 10.15 not the
    # CoreFoundation functions of fw_cf_new, UniformTypeIdentifiers and the XPC sessions, and IOUserServer.h is C++ only
    # before macOS 12; i386 has no __int128)
    if [ "$since" != - ] && ! version_ge "$SDKVER" "$since"; then continue; fi
    [ "$notarch" != "$arch" ] || continue
    if [ "$target" != - ] && ! version_ge "$DEPTARGET" "$target"; then continue; fi
    # (libstdc++: the SDKs of macOS 10.9 to 10.13 only)
    case $name in libstdcxx|opnew_libstdcxx) [ -d "$SDKDIR/usr/include/c++/4.2.1" ] || continue;; esac
    [ "$variant" = full ] && [ "$CORE" = 1 ] && continue
    # __MAC_16_0 and __IPHONE_19_0 are in the headers of macOS 26 and later
    # fw_doc_new links names of the documentation that macOS 26.0 added
    case $name in avail2|fw_doc_new) [ "${SDKVER%%.*}" -lt 26 ] 2>/dev/null && continue;; esac
    [ "$flags" = - ] && flags=
    [ "$libs" = - ] && libs=
    libs=${libs//,/ }
    flags=${flags//,/ }
    total=$((total + 1))
    ext=
    # (ld64 only warns about a missing startup object of Csu and links for macOS 10.8: that is a failure too)
    if build "$arch" "$lang" "$flags" "$PROG/$file" "$OUT/$name-$arch" "$libs" > "$OUT/$name-$arch.log" 2>&1 &&
       ! grep -q 'Csu support file' "$OUT/$name-$arch.log"; then
      echo "build ok    $name $arch"; built="$built $name-$arch"
    else
      echo "build FAIL  $name $arch"; head -n 3 "$OUT/$name-$arch.log" | sed 's/^/    /'; failed=$((failed + 1))
    fi
    if [ "$GCC" = 1 ] && [ "$MODE" = osxcross ] && [ "$lang" != objc ] && [ "$name" != opnew_libstdcxx ] && [ -x "$TARGET_DIR/bin/$arch-apple-$DARWIN-gcc" ]; then
      g=$arch-apple-$DARWIN-gcc; [ "$lang" = "c++" ] && g=$arch-apple-$DARWIN-g++
      total=$((total + 1))
      # (-stdlib is an option of Clang)
      gflags=${flags//-stdlib=libc++/}
      # shellcheck disable=SC2086
      if env -i HOME="$HOME" PATH="$TARGET_DIR/bin:$LLVM:/usr/bin:/bin" MACOSX_DEPLOYMENT_TARGET=$DEPTARGET $SDKROOT_ENV "$g" $gflags -O1 -w -o "$OUT/$name-$arch-gcc" "$PROG/$file" $libs > "$OUT/$name-$arch-gcc.log" 2>&1 &&
         ! grep -q 'Csu support file' "$OUT/$name-$arch-gcc.log"; then
        echo "build ok    $name $arch (GCC)"
      else
        echo "build FAIL  $name $arch (GCC)"; head -n 3 "$OUT/$name-$arch-gcc.log" | sed 's/^/    /'; failed=$((failed + 1))
      fi
    fi
    : "$ext"
  done <<EOF2
$PROGRAMS
EOF2
done

# minos_of FILE: the lowest macOS release that a program asks for (LC_BUILD_VERSION minos, LC_VERSION_MIN_MACOSX version)
minos_of() {
  local od=llvm-objdump
  [ -n "${LLVM:-}" ] && [ -x "$LLVM/llvm-objdump" ] && od=$LLVM/llvm-objdump
  "$od" --macho --private-headers "$1" 2>/dev/null |
    awk '$1 == "cmd" { c = $2 } c == "LC_BUILD_VERSION" && $1 == "minos" { print $2; exit } c == "LC_VERSION_MIN_MACOSX" && $1 == "version" { print $2; exit }'
}

# the load command of every program (LC_VERSION_MIN_MACOSX or LC_BUILD_VERSION) names the deployment target
# (an arm64 program: at least 11.0, which Clang raises it to)
for p in $built; do
  want=$DEPTARGET
  if [ "${p##*-}" = arm64 ] && ! version_ge "$want" 11.0; then want=11.0; fi
  have=$(minos_of "$OUT/$p")
  if [ "$have" != "$want" ]; then echo "target FAIL $p: the program has $have, not $want"; failed=$((failed + 1)); fi
done

if [ -n "$SSH" ]; then
  # the programs of the architecture of the Mac; ssh with the options of the user
  rarch=$(ssh "$SSH" uname -m 2>/dev/null)
  case $rarch in arm64) rarch=arm64;; x86_64) rarch=x86_64;; *) echo "run.sh: cannot ask $SSH for its architecture" >&2; rarch=; sshfailed=1;; esac
  hostver=$(ssh "$SSH" sw_vers -productVersion 2>/dev/null)
  # the architectures of the programs that run there
  rarchs=$rarch
  if [ -n "$rarch" ]; then
    rdir=open-sdk-tests/tests.$$
    if ssh "$SSH" "mkdir -p $rdir"; then
      # a Mac that runs i386 programs: the built i386 program hello runs there (macOS 10.15 and later do not run i386)
      if [ "$rarch" = x86_64 ] && [ -f "$OUT/hello-i386" ]; then
        if scp -q "$OUT/hello-i386" "$SSH:$rdir/" && ssh "$SSH" "cd $rdir && ./hello-i386" >/dev/null 2>&1; then
          rarchs="x86_64 i386"
          echo "run.sh: $SSH runs i386 programs"
        else
          echo "run.sh: $SSH does not run the i386 program hello: the i386 programs are not run"
        fi
      fi
      for p in $built; do
        case " $rarchs " in *" ${p##*-} "*) scp -q "$OUT/$p" "$SSH:$rdir/" || { echo "run.sh: scp of $p to $SSH failed" >&2; sshfailed=1; } ;; esac
      done
    else
      echo "run.sh: cannot create $rdir on $SSH" >&2; sshfailed=1
    fi
    for p in $built; do
      # (the name of a program ends with its architecture)
      case " $rarchs " in
        *" ${p##*-} "*)
          # a program that asks for a newer macOS than the Mac has is not run
          need=$(minos_of "$OUT/$p")
          # (its functions came with macOS 10.14, also if the deployment target is lower)
          case $p in recursive_lock-*) [ -z "$need" ] || version_ge "$need" 10.14 || need=10.14;; esac
          if [ -n "$need" ] && [ -n "$hostver" ] && ! version_ge "$hostver" "$need"; then
            echo "run skipped $p (needs macOS $need)"; continue
          fi
          ran=$((ran + 1))
          if ssh "$SSH" "cd $rdir && echo test | ./$p" > "$OUT/$p.run" 2>&1; then echo "run ok      $p"
          else echo "run FAIL    $p"; head -n 3 "$OUT/$p.run" | sed 's/^/    /'; runfailed=$((runfailed + 1)); fi;;
      esac
    done
    ssh "$SSH" "rm -rf $rdir; rmdir open-sdk-tests 2>/dev/null; true"
  fi
fi

echo "$((total - failed)) of $total programs built; $((ran - runfailed)) of $ran ran"
if [ -n "$SSH" ] && [ "$ran" = 0 ] && [ "$sshfailed" = 0 ]; then
  echo "run.sh: --ssh $SSH: no program ran" >&2; sshfailed=1
fi
[ "$failed" = 0 ] && [ "$runfailed" = 0 ] && [ "$sshfailed" = 0 ]
