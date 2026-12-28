#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Tests of the functions of lib/common.sh and lib/fetch.sh that need neither
# network nor a compiler: tests/unit/test_common.sh
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$HERE/../.." && pwd)
T=$(mktemp -d "${TMPDIR:-/tmp}/open-sdk-test.XXXXXX") || exit 2
trap 'rm -rf "$T"' EXIT
fail=0 n=0

check() { # description, ok or no
  n=$((n + 1))
  if [ "$2" = ok ]; then echo "ok $n - $1"; else echo "not ok $n - $1"; fail=1; fi
}
is() { [ "$1" = "$2" ] && echo ok || { echo "   got '$1', want '$2'" >&2; echo no; }; }

# lib: run a function of lib/common.sh and lib/fetch.sh in a subshell with
# the variables of make-open-sdk.sh that it reads
# shellcheck disable=SC2034  # the variables are read by the functions
lib() (
  SELF=$ROOT HELPERS=$ROOT/helpers DATA=$ROOT/data SDK_VERSION=${SDK_VERSION:-26.5} STAGE=$T/stage
  PROJECTS="Libsystem Libsystem-1356.100.2.0.1 0123
libffi libffi-40 4567
Security Security-58286.270.3.0.1 89ab"
  . "$ROOT/lib/common.sh"
  . "$ROOT/lib/fetch.sh"
  . "$ROOT/lib/multi.sh"
  . "$ROOT/lib/frameworks.sh"
  . "$ROOT/lib/headers.sh"
  . "$ROOT/lib/host.sh"
  . "$ROOT/lib/meta.sh"
  "$@"
)

check "version_lt 11.3 14.3" "$(lib version_lt 11.3 14.3 && echo ok || echo no)"
check "version_lt 14.10 14.3 is false" "$(lib version_lt 14.10 14.3 && echo no || echo ok)"
check "version_lt 14.3 14.3 is false" "$(lib version_lt 14.3 14.3 && echo no || echo ok)"
check "version_lt 26.5 26.5.1" "$(lib version_lt 26.5 26.5.1 && echo ok || echo no)"

check "tag_version takes at most three components" "$(is "$(lib tag_version Libsystem)" 1356.100.2)"
check "tag_version of a short tag" "$(is "$(lib tag_version libffi)" 40)"
check "tag_version of a project that is not in the manifest fails" "$(lib tag_version nothere >/dev/null 2>&1 && echo no || echo ok)"
check "lib_current of a tag: entry" "$(is "$(lib lib_current libSystem.B)" 1356.100.2)"
check "lib_current of a number" "$(is "$(lib lib_current libz.1)" 1.2.12)"
check "tag_version ends at a component above 255" "$(is "$(lib tag_version Security)" 58286)"
check "lib_current of a release with a line in data/library-versions.txt" "$(is "$(SDK_VERSION=10.15 lib lib_current libz.1)" 1.2.11)"
check "lib_compat of a release without one" "$(is "$(SDK_VERSION=10.15 lib lib_compat libexpat.1)" 7)"
mkdir -p "$T/ex/a"; : > "$T/ex/a/one.h"; : > "$T/ex/two.h"
check "existing_paths keeps the order and leaves out what is missing" "$(is "$(lib existing_paths "$T/ex" two.h a/no.h a/one.h)" "two.h a/one.h")"
check "framework_in_release of a framework of every release" "$(SDK_VERSION=10.9 lib framework_in_release Carbon && echo ok || echo no)"
check "framework_in_release of a framework that is newer than the release" "$(SDK_VERSION=10.15 lib framework_in_release UniformTypeIdentifiers && echo no || echo ok)"
check "  and of the first release that has it" "$(SDK_VERSION=11.3 lib framework_in_release UniformTypeIdentifiers && echo ok || echo no)"
check "framework_in_release of a framework without a line fails" "$(is "$(lib framework_in_release NoSuch 2>&1)" "make-open-sdk.sh: data/frameworks.txt has no line for NoSuch")"
printf '# head\n_x - doc\n_y 10.15 doc\n_z 11.0 webkit\n' > "$T/rel.txt"
check "release_symbols of column 2" "$(is "$(SDK_VERSION=10.15 lib release_symbols "$T/rel.txt" 2 | tr '\n' ' ')" "_x _y ")"
check "lib_field reads the install name" "$(is "$(lib lib_field libz.1 2)" /usr/lib/libz.1.dylib)"

printf '# head\n_a   # source\n\n  _b\n# _c\n' > "$T/syms.txt"
check "symbol_list skips comments and empty lines" "$(is "$(lib symbol_list "$T/syms.txt" | tr '\n' ' ')" "_a _b ")"
check "syms_for_archs gives both architectures" "$(is "$(lib syms_for_archs "$T/syms.txt" | tr '\n' ',')" "x86_64 _a,x86_64 _b,arm64 _a,arm64 _b,")"

printf '# head\n_a all\n_b x86_64   # only here\n_c arm64\n' > "$T/byarch.txt"
printf '_a all\n_b x86_64,i386\n_c x86_64,arm64\n_d all !10.13\n_e i386 10.13\n' > "$T/byarch2.txt"
check "syms_by_arch takes lists of architectures and releases" "$(is "$(TBD_ARCHS="i386 x86_64 arm64" SDK_VERSION=10.13 lib syms_by_arch "$T/byarch2.txt" | tr '\n' ',')" "i386 _a,i386 _b,i386 _e,x86_64 _a,x86_64 _b,x86_64 _c,arm64 _a,arm64 _c,")"
check "  and a release that a line excludes" "$(is "$(TBD_ARCHS="x86_64" SDK_VERSION=11.3 lib syms_by_arch "$T/byarch2.txt" | tr '\n' ',')" "x86_64 _a,x86_64 _b,x86_64 _c,x86_64 _d,")"
check "syms_by_arch gives the symbols of each architecture" "$(is "$(lib syms_by_arch "$T/byarch.txt" | tr '\n' ',')" "x86_64 _a,x86_64 _b,arm64 _a,arm64 _c,")"
for bad in '_a' '_a ppc' '_a all 10.13 x' '_a x86_64,ppc' '_a all,arm64' '_a all 10.8' '_a all !10.13.6' '_a all 10.13,' '_a all !'; do
  printf '%s\n' "$bad" > "$T/badarch.txt"
  check "syms_by_arch refuses the line '$bad'" "$(lib syms_by_arch "$T/badarch.txt" >/dev/null 2>&1 && echo no || echo ok)"
done
printf '# head\n_a func 10.0 p/a\n_b data 26.0 p/b gnustep-gui\n_c func - p/c\n_d func 14.4 p/d\n_e data 14.3.1 p/e\n_f data 10.15.6 p/f\n' > "$T/doc.txt"
check "doc_symbols leaves out the symbols of later releases" "$(is "$(SDK_VERSION=14.3 lib doc_symbols "$T/doc.txt" | tr '\n' ' ')" "_a _c _e _f ")"
check "  a release counts with its point releases" "$(is "$(SDK_VERSION=10.15 lib doc_symbols "$T/doc.txt" | tr '\n' ' ')" "_a _c _f ")"
check "doc_symbols of 26.5" "$(is "$(lib doc_symbols "$T/doc.txt" | tr '\n' ' ')" "_a _b _c _d _e _f ")"
printf '_a func\n' > "$T/baddoc.txt"
check "doc_symbols refuses a short line" "$(lib doc_symbols "$T/baddoc.txt" >/dev/null 2>&1 && echo no || echo ok)"
printf '_a func x.1 p/a\n' > "$T/baddoc.txt"
check "doc_symbols refuses a bad release" "$(lib doc_symbols "$T/baddoc.txt" >/dev/null 2>&1 && echo no || echo ok)"
crt=$(lib syms_by_arch "$ROOT/data/symbols/compiler-rt.txt")
check "compiler-rt.txt: 132 symbols for x86_64 and 60 for arm64" "$(is "$(echo "$crt" | grep -c '^x86_64 ') $(echo "$crt" | grep -c '^arm64 ')" "132 60")"
check "  ___udivti3 for both, the x87 and arm64-less ones only for x86_64" "$(is "$(echo "$crt" | grep -E ' (___udivti3|___divxc3|___enable_execute_stack)$' | tr '\n' ',')" "x86_64 ___divxc3,x86_64 ___enable_execute_stack,x86_64 ___udivti3,arm64 ___udivti3,")"
crt13=$(TBD_ARCHS="i386 x86_64" SDK_VERSION=10.13 lib syms_by_arch "$ROOT/data/symbols/compiler-rt.txt")
check "  98 for i386 (macOS 10.13), without the 128-bit builtins, with the x87 ones" "$(is "$(echo "$crt13" | grep -c '^i386 ') $(echo "$crt13" | grep -cE '^i386 .*ti[0-9a-z]*$') $(echo "$crt13" | grep -c '^i386 ___divxc3$')" "98 0 1")"
check "  the arm64 ones that LLVM's ios7-arm64.txt lists, not ___divdc3" "$(is "$(echo "$crt" | grep -E '^arm64 ___(divdc3|divti3|muldc3|popcountdi2)$' | tr '\n' ',')" "arm64 ___divti3,arm64 ___muldc3,")"
check "  no tf variants" "$(echo "$crt" | grep -qE '(tf|tc3)' && echo no || echo ok)"
check "  and no duplicates" "$(is "$(echo "$crt" | sort | uniq -d | wc -l | tr -d ' ')" 0)"
ex265=$(lib syms_by_arch "$ROOT/data/symbols/libsystem-extra.txt")
ex1012=$(TBD_ARCHS=x86_64 SDK_VERSION=10.12 lib syms_by_arch "$ROOT/data/symbols/libsystem-extra.txt")
check "libsystem-extra.txt: 62 symbols for each architecture of 26.5" "$(is "$(echo "$ex265" | grep -c '^x86_64 ') $(echo "$ex265" | grep -c '^arm64 ')" "62 62")"
check "  59 for x86_64 of macOS 10.12, with _os_log_create, ___exp10 and ___sincos_stret, without _os_log_impl (no os/log.h)" "$(is "$(echo "$ex1012" | wc -l | tr -d ' ') $(echo "$ex1012" | grep -c ' _os_log_create$') $(echo "$ex1012" | grep -c ' ___exp10$') $(echo "$ex1012" | grep -c ' ___sincos_stret$') $(echo "$ex1012" | grep -c ' __os_log_impl$')" "59 1 1 1 0")"
ex1011=$(TBD_ARCHS=x86_64 SDK_VERSION=10.11 lib syms_by_arch "$ROOT/data/symbols/libsystem-extra.txt")
check "  the two functions of sysdir.h from macOS 10.12 on" "$(is "$(echo "$ex1012" | grep -c ' _sysdir_') $(echo "$ex1011" | grep -c ' _sysdir_')" "2 0")"
ex1010=$(TBD_ARCHS=x86_64 SDK_VERSION=10.10 lib syms_by_arch "$ROOT/data/symbols/libsystem-extra.txt")
check "  __pthread_mutex_enable_legacy_mode from macOS 10.11 on" "$(is "$(echo "$ex1011" | grep -c ' __pthread_mutex_enable_legacy_mode$') $(echo "$ex1010" | grep -c ' __pthread_mutex_enable_legacy_mode$')" "1 0")"
ex1013=$(TBD_ARCHS="i386 x86_64" SDK_VERSION=10.13 lib syms_by_arch "$ROOT/data/symbols/libsystem-extra.txt")
check "  macOS 10.13: ___exp10f for i386 and x86_64, ___sincosf_stret only for x86_64" "$(is "$(echo "$ex1013" | grep -E ' ___(exp10f|sincosf_stret)$' | tr '\n' ',')" "i386 ___exp10f,x86_64 ___exp10f,x86_64 ___sincosf_stret,")"
check "  the ten sinpi, cospi, tanpi and sincospi names for x86_64, none for i386" "$(is "$(echo "$ex1013" | grep -cE '^x86_64 ___(sin|cos|tan|sincos)pif?(_stret)?$') $(echo "$ex1013" | grep -cE '^i386 .*pif?(_stret)?$')" "10 0")"
ex1014=$(TBD_ARCHS=x86_64 SDK_VERSION=10.14 lib syms_by_arch "$ROOT/data/symbols/libsystem-extra.txt")
check "  macOS 10.14 (os/log.h): __os_log_impl, _os_log_type_enabled, __os_log_default, _os_log_create" "$(is "$(echo "$ex1014" | grep -cE ' (__os_log_impl|_os_log_type_enabled|__os_log_default|_os_log_create)$')" 4)"
unw=$(lib syms_by_arch "$ROOT/data/symbols/libunwind.txt")
check "libunwind.txt: 3 symbols for each architecture" "$(is "$(echo "$unw" | grep -c '^x86_64 ') $(echo "$unw" | grep -c '^arm64 ')" "3 3")"
check "  and no duplicates" "$(is "$(echo "$unw" | sort | uniq -d | wc -l | tr -d ' ')" 0)"
unw13=$(TBD_ARCHS="i386 x86_64" SDK_VERSION=10.13 lib syms_by_arch "$ROOT/data/symbols/libunwind.txt")
check "  macOS 10.13 exports only unw_iterate_dwarf_unwind_cache" "$(is "$(echo "$unw13" | tr '\n' ',')" "i386 _unw_iterate_dwarf_unwind_cache,x86_64 _unw_iterate_dwarf_unwind_cache,")"

lib mk_lib_tbd libz.1 "$T/libz.1.tbd" <(lib syms_for_archs "$T/syms.txt") >/dev/null 2>&1
check "mk_lib_tbd writes the install name of data/libraries.txt" "$(grep -q "^install-name: *'/usr/lib/libz.1.dylib'" "$T/libz.1.tbd" && echo ok || echo no)"
check "  and its versions" "$(grep -q '^current-version: 1.2.12' "$T/libz.1.tbd" && grep -q '^compatibility-version: 1$' "$T/libz.1.tbd" && echo ok || echo no)"
check "mk_lib_tbd of a library that is not in the table fails" "$(lib mk_lib_tbd nothere "$T/x.tbd" "$T/syms.txt" >/dev/null 2>&1 && echo no || echo ok)"

# fw_layout: the layout of a framework bundle, with the install name of data/libraries.txt
fwl() ( # shellcheck disable=SC2034
  SELF=$ROOT HELPERS=$ROOT/helpers DATA=$ROOT/data SDK_VERSION=26.5 STAGE=$T/stage STAGE_FW=$T/stage/fw
  . "$ROOT/lib/common.sh"
  . "$ROOT/lib/frameworks.sh"
  "$@"
)
mkdir -p "$T/stage/fw/Foundation.framework" "$T/stage/fw/CoreServices.framework/Versions/A/Headers" "$T/stage/fw/CoreFoundation.framework/Headers"
for f in Foundation CoreServices CoreFoundation; do echo tbd > "$T/stage/fw/$f.framework/$f.tbd"; done
echo h > "$T/stage/fw/CoreFoundation.framework/Headers/a.h"
echo h > "$T/stage/fw/CoreServices.framework/Versions/A/Headers/b.h"
fwl fw_layout >/dev/null 2>&1; fwl fw_layout >/dev/null 2>&1   # twice: it is safe to repeat
F=$T/stage/fw
check "fw_layout: the .tbd is in Versions/<letter of the install name> (Foundation: C)" "$(is "$(cat "$F/Foundation.framework/Versions/C/Foundation.tbd" 2>&1)" tbd)"
check "  Versions/Current is a link to it" "$(is "$(readlink "$F/Foundation.framework/Versions/Current")" C)"
check "  Name.tbd at the top is a link to Versions/Current/Name.tbd" "$(is "$(readlink "$F/Foundation.framework/Foundation.tbd")" Versions/Current/Foundation.tbd)"
check "  Headers are moved and linked" "$(is "$(readlink "$F/CoreFoundation.framework/Headers") $(cat "$F/CoreFoundation.framework/Versions/A/Headers/a.h")" "Versions/Current/Headers h")"
check "  Headers that are in Versions/A already are linked" "$(is "$(cat "$F/CoreServices.framework/Headers/b.h")" h)"
check "  there is no Headers where there were none" "$(test -e "$F/Foundation.framework/Headers" && echo no || echo ok)"
echo x > "$T/stage/fw/Foundation.framework/Headers"; mkdir -p "$T/stage/fw/Foundation.framework/Versions/C/Headers"
check "  a file that would overwrite one of Versions fails" "$(fwl fw_layout >/dev/null 2>&1 && echo no || echo ok)"

# headers_need_os_availability: a header other than os/availability.h includes it
mkdir -p "$T/inc/os" "$T/inc/dispatch"
printf '#include <os/availability.h>\n' > "$T/inc/os/availability.h"
check "headers_need_os_availability: not if only os/availability.h includes it" "$(STAGE_INC=$T/inc lib headers_need_os_availability && echo no || echo ok)"
printf '# include <os/availability.h>\n' > "$T/inc/dispatch/base.h"
check "  but if another header does" "$(STAGE_INC=$T/inc lib headers_need_os_availability && echo ok || echo no)"
rm -rf "$T/inc"

# check_tools: llvm-nm (next to clang or in the PATH) for the SDKs with i386
mkdir -p "$T/tools" "$T/cl"
for t in python3 perl sed awk cut tr sort find dirname; do ln -s "$(command -v "$t")" "$T/tools/$t"; done
printf '#!/bin/sh\nexit 0\n' > "$T/cl/clang"; chmod +x "$T/cl/clang"
ct() { PATH=$T/tools CLANG=$T/cl/clang STEPS=cxx lib check_tools; }
check "check_tools without llvm-nm fails for i386" "$(TBD_ARCHS="i386 x86_64" ct 2>&1 | grep -q 'llvm-nm is needed' && echo ok || echo no)"
check "  but not without i386" "$(TBD_ARCHS="x86_64 arm64" ct >/dev/null 2>&1 && echo ok || echo no)"
cp "$T/cl/clang" "$T/cl/llvm-nm"
check "  and not with llvm-nm next to clang" "$(TBD_ARCHS="i386 x86_64" ct >/dev/null 2>&1 && echo ok || echo no)"
rm -rf "$T/tools" "$T/cl"

# make_shims: mig-cc names the osfmk of the work directory's xnu, install the install of the PATH
mkdir -p "$T/h/bin"; : > "$T/h/bin/mig"
(HOST=$T/h SRC="$T/s r'c" lib make_shims)
check "make_shims: mig-cc adds the osfmk of SRC after the -I" "$(is "$(CLANG="echo" "$T/h/bin/mig-cc" -arch x86_64 -I x a.defs)" "-target x86_64-apple-macosx10.13 -I x a.defs -idirafter $T/s r'c/xnu/osfmk")"
echo data > "$T/h/src"
"$T/h/bin/install" -o 0 -g 0 -m 644 "$T/h/src" "$T/h/dst"
check "  install leaves out -o and -g and copies" "$(is "$(cat "$T/h/dst")" data)"
check "  with the install that the PATH had" "$(grep -q "^exec '$(command -v install)' " "$T/h/bin/install" && echo ok || echo no)"
rm -rf "$T/h"

printf 'one\ntwo\n' > "$T/f"
lib sed_inplace "$T/f" 's/one/1/'
check "sed_inplace changes the file" "$(is "$(tr '\n' ' ' < "$T/f")" "1 two ")"
check "  and leaves no temporary file" "$(set -- "$T"/f.*; [ ! -e "$1" ] && echo ok || echo no)"

mkdir -p "$T/from/d" "$T/to"; echo x > "$T/from/d/file"; ln -s d/file "$T/from/link"
lib copy_tree "$T/from" "$T/to"
check "copy_tree copies files" "$([ -f "$T/to/d/file" ] && echo ok || echo no)"
check "  and keeps links" "$(is "$(readlink "$T/to/link")" d/file)"

check "default_release is the release marked default" "$(is "$(lib default_release)" "$(awk '$7 == "default" { print $1 }' "$ROOT/data/releases.txt")")"
check "releases full starts with 10.14" "$(is "$(lib releases full | head -n 1)" 10.14)"
check "releases lists the core releases too" "$(is "$(lib releases | head -n 1)" 10.9)"
check "release_value gives the libc++ of a release" "$(is "$(lib release_value 14.3 2)" 16.0.6)"
check "llvm_commit of a release of the table" "$(lib llvm_commit 16.0.6 | grep -Eq '^[0-9a-f]{40}$' && echo ok || echo no)"
check "manifest_projects gives three fields" "$(lib manifest_projects "$ROOT/data/manifests/macos-265.txt" | awk 'NF != 3 { bad = 1 } END { print (NR > 10 && !bad) ? "ok" : "no" }')"
check "manifest_xz gives the commit" "$(lib manifest_xz "$ROOT/data/manifests/macos-265.txt" 4 | grep -Eq '^[0-9a-f]{40}$' && echo ok || echo no)"
check "manifest_sqlite gives the URL" "$(lib manifest_sqlite "$ROOT/data/manifests/macos-265.txt" 2 | grep -q '^https://.*\.zip$' && echo ok || echo no)"

lib install_own_files all
check "install_own_files copies the own headers by their path" "$(cmp -s "$ROOT/data/headers/usr/include/os/log.h" "$T/stage/usr/include/os/log.h" && echo ok || echo no)"
check "  only those of the variant" "$([ ! -e "$T/stage/usr/include/xpc/xpc.h" ] && echo ok || echo no)"
check "  and no fallback" "$([ ! -e "$T/stage/usr/include/libDER/DERItem.h" ] && echo ok || echo no)"

mkdir -p "$T/src/old" "$T/src/new"; echo tag-1 > "$T/src/old/.oc-tag"; echo tag-2 > "$T/src/new/.open-sdk-tag"
# shellcheck disable=SC2034  # SRC is read by migrate_tag_marks
(SRC=$T/src; lib migrate_tag_marks)
check "migrate_tag_marks renames the mark .oc-tag" "$(is "$(cat "$T/src/old/.open-sdk-tag" 2>/dev/null)" tag-1)"
check "  and keeps the new marks" "$([ ! -e "$T/src/old/.oc-tag" ] && [ "$(cat "$T/src/new/.open-sdk-tag")" = tag-2 ] && echo ok || echo no)"

# the mark of the stage
mkdir -p "$T/stage"
check "stage_mark_check without a mark fails" "$(lib stage_mark_check release=26.5 >/dev/null 2>&1 && echo no || echo ok)"
lib stage_mark_set release 26.5; lib stage_mark_set variant core; lib stage_mark_set libcxx 21.1.8
check "stage_mark_check of the same values passes" "$(lib stage_mark_check release=26.5 variant=core libcxx=21.1.8 && echo ok || echo no)"
check "stage_mark_check of another release fails" "$(lib stage_mark_check release=14.3 >/dev/null 2>&1 && echo no || echo ok)"
check "  and names both releases" "$(lib stage_mark_check release=14.3 2>&1 | grep -q 'release 26.5, not for release 14.3' && echo ok || echo no)"
check "stage_mark_check of another variant fails" "$(lib stage_mark_check variant=full >/dev/null 2>&1 && echo no || echo ok)"
check "stage_mark_check of another libc++ fails" "$(lib stage_mark_check libcxx=20.1.0 >/dev/null 2>&1 && echo no || echo ok)"
lib stage_mark_set release 14.3
check "stage_mark_set replaces a key and keeps the others" "$(is "$(sort "$T/stage/.open-sdk-stage" | tr '\n' ' ')" 'libcxx 21.1.8 release 14.3 variant core ')"

# --macos LIST (lib/multi.sh)
nl=$'\n'
check "a list of two releases" "$(is "$(lib expand_macos_list 14.3,26.5 full)" "14.3 full${nl}26.5 full")"
check "a release twice is made once" "$(is "$(lib expand_macos_list 26.5,14.3,26.5 core)" "26.5 core${nl}14.3 core")"
check "a single release is a list of one" "$(is "$(lib expand_macos_list 14.3 full)" "14.3 full")"
check "all with --core: every release is core" "$(is "$(lib expand_macos_list all core | cut -d' ' -f2 | sort -u)" core)"
check "all: core for the releases without a full SDK, else full" "$(is "$(lib expand_macos_list all full | tr '\n' ' ')" "10.9 core 10.10 core 10.11 core 10.12 core 10.13 core 10.14 full 10.15 full 11.3 full 12.3 full 13.3 full 14.3 full 15.5 full 26.0 full 26.5 full ")"
check "all has every release of data/releases.txt" "$(is "$(lib expand_macos_list all full | wc -l | tr -d ' ')" "$(lib releases | wc -l | tr -d ' ')")"
check "a named release without a full SDK fails (2)" "$(lib expand_macos_list 14.3,10.13 full >/dev/null 2>&1; [ $? = 2 ] && echo ok || echo no)"
check "  but not with --core" "$(is "$(lib expand_macos_list 14.3,10.13 core | wc -l | tr -d ' ')" 2)"
check "an unknown release fails (1)" "$(lib expand_macos_list 14.3,9.9 core >/dev/null 2>&1; [ $? = 1 ] && echo ok || echo no)"
for bad in "" "," "14.3," ",14.3" 14.3,,26.5 "14.3 26.5" x 14.3,x ALL 14; do
  check "the list '$bad' is refused (2)" "$(lib expand_macos_list "$bad" full >/dev/null 2>&1; [ $? = 2 ] && echo ok || echo no)"
done
check "--release: the full and the core SDK, only the core one for the releases without a full SDK" "$(is "$(lib expand_release_list | tr '\n' ' ')" "10.9 core 10.10 core 10.11 core 10.12 core 10.13 core 10.14 full 10.14 core 10.15 full 10.15 core 11.3 full 11.3 core 12.3 full 12.3 core 13.3 full 13.3 core 14.3 full 14.3 core 15.5 full 15.5 core 26.0 full 26.0 core 26.5 full 26.5 core ")"
check "tarball_name of the full SDK" "$(is "$(lib tarball_name 14.3 full abc1234)" MacOSX14.3-open-sdk-abc1234.tar.xz)"
check "tarball_name of the core SDK" "$(is "$(lib tarball_name 14.3 core abc1234)" MacOSX14.3-open-core-sdk-abc1234.tar.xz)"
printf 'abc\n' > "$T/sum.txt"
check "sha256_of" "$(is "$(lib sha256_of "$T/sum.txt")" edeaaff3f1774ad2888673770c6d64097e391bc362d7d6fb34982ddf0efd18cb)"

# meta_version_map: no key twice (the second 10.15 of the map of macOS 10.15 replaced 13.1 by 13.0)
dupkeys() { python3 -I -c '
import json, sys
def pairs(l):
    ks = [k for k, v in l]
    if len(ks) != len(set(ks)):
        sys.exit("duplicate key in %s" % ks)
    return dict(l)
print(json.dumps(json.loads("{" + sys.stdin.read().rstrip(",") + "}", object_pairs_hook=pairs)["VersionMap"], sort_keys=True))'; }
check "meta_version_map of 10.15 (iOS 13.0): every key once, 10.15 is 13.1" "$(is "$(lib meta_version_map 10.15 13.0 | dupkeys)" '{"iOSMac_macOS": {"13.1": "10.15"}, "macOS_iOSMac": {"10.15": "13.1"}}')"
check "meta_version_map of 11.3 (iOS 14.5)" "$(is "$(lib meta_version_map 11.3 14.5 | dupkeys)" '{"iOSMac_macOS": {"13.1": "10.15", "14.5": "11.3"}, "macOS_iOSMac": {"10.15": "13.1", "11.3": "14.5"}}')"

# tests/projects.sh verify_compiler: an arm64 program gets at least minos 11.0, the others the target
eval "$(sed -n '/^version_ge() /p; /^want_minos() {/,/^}/p' "$ROOT/tests/projects.sh")"
check "want_minos: arm64 below 11.0 is raised to 11.0" "$(is "$(want_minos arm64 10.13)" 11.0)"
check "want_minos: arm64 at 11.0 and above keeps the target" "$(is "$(want_minos arm64 11.0) $(want_minos arm64 26.5)" "11.0 26.5")"
check "want_minos: x86_64 and i386 keep the target" "$(is "$(want_minos x86_64 10.13) $(want_minos i386 10.9)" "10.13 10.9")"

echo "1..$n"
exit $fail
