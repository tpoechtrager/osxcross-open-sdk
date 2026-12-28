#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# libc++ and libc++abi.
# Sourced by make-open-sdk.sh; not meant to be run on its own.

# ---------------------------------------------------------------------------
# C++: libc++ / libc++abi from the LLVM release that matches the macOS release
# (macOS 14: LLVM 16.0.6, _LIBCPP_VERSION 160006)
# ---------------------------------------------------------------------------

step_cxx() {
  FETCH_QUIET=1 fetch_llvm
  local I=$STAGE_INC/c++/v1   # the headers of libc++
  log "CXX"
  if ! has_libcxx; then
    mkdir -p "$STAGE_INC/c++" "$STAGE_LIB" "$STAGE_WORK"
    stubs_libstdcxx
    return 0
  fi
  echo "libc++ headers"
  rm -rf "$I"; mkdir -p "$I" "$STAGE_LIB" "$STAGE_WORK"
  copy_tree "$SRC/llvm-project/libcxx/include" "$I"
  rm -f "$I/CMakeLists.txt" "$I/__config_site.in" "$I/libcxx.imp"
  # Upstream LLVM 16 marks <format> as unavailable on Apple platforms (the
  # dylib was not considered ready), which breaks every <chrono> include in
  # C++20 mode: the marking is taken out (the later releases do not have it).
  if [ -f "$I/__availability" ]; then
    perl -0pi -e 's/(#\s+define _LIBCPP_AVAILABILITY_FORMAT)\s*\\\n\s*__attribute__\(\(unavailable\)\)\n#\s+define _LIBCPP_AVAILABILITY_DISABLE_FTM___cpp_lib_format/$1\n\/\/ #   define _LIBCPP_AVAILABILITY_DISABLE_FTM___cpp_lib_format/' "$I/__availability"
    if grep -q '^// #   define _LIBCPP_AVAILABILITY_DISABLE_FTM___cpp_lib_format' "$I/__availability"; then
      add_notice "$I/__availability" "the marking of <format> as unavailable removed"
    fi
  fi
  cp "$SRC"/llvm-project/libcxxabi/include/{cxxabi.h,__cxxabi_config.h} "$I/"
  python3 -I "$HELPERS/write_cxx_config_site.py" "$SRC/llvm-project/libcxx/include/__config_site.in" "$I/__config_site"
  # LLVM 17 and later: the header of the assertion handler is made by CMake
  # from the vendor template (a vendor may bring its own)
  local ah=$SRC/llvm-project/libcxx/vendor/llvm/default_assertion_handler.in
  [ -f "$ah" ] && cp "$ah" "$I/__assertion_handler"
  echo "libc++ stub"
  # the libc++ of macOS 10.12 to 10.14 has only the names of an older LLVM release (data/libcxx-abi.txt)
  local ABI_FILTER
  ABI_FILTER=$(data_lines "$DATA/libcxx-abi.txt" | awk -v r="$SDK_VERSION" -v d="$DATA" '$1 == r { print d "/symbols/" $2 }')
  # iOS 10.3 has the libc++ of the time of macOS 10.12: the same filter
  [ -z "${IOS_VERSION:-}" ] || ABI_FILTER=$DATA/symbols/libcxx-abi-4.0.0.txt
  echo "libc++abi stub"
  # the targets of the architectures without an ABI list and of their reference arm64 (the platform's; arm64
  # watches need watchOS 26.0, clang raises the target)
  local targets=() a
  if [ "$PLATFORM" != macosx ]; then
    for a in $TBD_ARCHS arm64; do
      case $a in arm64|arm64_32|armv*) targets+=(--target "$a=$(plat_target "$a" "${PLAT_VERSION:-$SDK_VERSION}")");; esac
    done
  fi
  quiet python3 -I "$HELPERS/cxx_syms.py" "$SRC/llvm-project" "$STAGE_WORK" --archs "$TBD_ARCHS" --stage "$STAGE" --clang "$CLANG_PATH" --target-version "$SDK_VERSION" \
    ${targets[@]+"${targets[@]}"} \
    ${ABI_FILTER:+--abi-filter "$ABI_FILTER"}   # (it prints the counts of symbols)
  # (LLVM 20 and later, see the file; not in the libc++ of --ios-version)
  if [ "${LIBCXX_VERSION%%.*}" -ge 20 ] && [ -z "${IOS_VERSION:-}" ]; then
    syms_for_archs "$DATA/symbols/libcxx-extra.txt" >> "$STAGE_WORK/libcxx.syms"
  fi
  # the typed operator new/delete (LLVM 19 and later, see the file): treated
  # like the operators of new-delete.exp, which libc++ re-exports (chosen)
  if [ "${LIBCXX_VERSION%%.*}" -ge 19 ] && [ -z "${IOS_VERSION:-}" ]; then
    syms_for_archs "$DATA/symbols/libcxxabi-typed-new.txt" | tee -a "$STAGE_WORK/libcxxabi-reexported.syms" >> "$STAGE_WORK/libcxxabi.syms"
  fi
  [ -z "${IOS_VERSION:-}" ] || cxx_cut libcxx libcxxabi libcxxabi-reexported libcxxabi-weak
  mk_lib_tbd libc++abi "$STAGE_LIB/libc++abi.tbd" "$STAGE_WORK/libcxxabi.syms" --weak-symbols "$STAGE_WORK/libcxxabi-weak.syms"
  # libc++.1.dylib re-exports libc++abi (libcxx/CMakeLists.txt, LIBCXX_CXX_ABI
  # system-libcxxabi on Apple platforms); the stub lists its symbols so that
  # programs only record libc++.1; not those of symbols-not-reexported.exp, which
  # only libc++abi exports
  mk_lib_tbd libc++.1 "$STAGE_LIB/libc++.1.tbd" "$STAGE_WORK/libcxx.syms" --reexport-symbols "$STAGE_WORK/libcxxabi-reexported.syms" \
    --weak-symbols "$STAGE_WORK/libcxxabi-weak.syms"
  ln -sf libc++.1.tbd "$STAGE_LIB/libc++.tbd"
  # libstdc++ (GCC 4.2.1) of macOS 10.9 to 10.13: the headers and the symbols of the export lists of libstdcxx
  if in_manifest libstdcxx; then
    stubs_libstdcxx
  fi
}

# cxx_cut NAME...: take the names of data/symbols/ios-cxx-introduced.txt that came after IOS_VERSION out of the lists
cxx_cut() {
  local pattern n
  pattern=$(data_lines "$DATA/symbols/ios-cxx-introduced.txt" | awk -v v="$IOS_VERSION" '
    BEGIN { split(v, have, ".") }
    { split($2, came, "."); if ($2 == "later" || came[1] + 0 > have[1] + 0 || (came[1] + 0 == have[1] + 0 && came[2] + 0 > have[2] + 0)) { printf "%s%s", sep, $1; sep = "|" } }')
  [ -n "$pattern" ] || return 0
  for n in "$@"; do
    awk -v p="$pattern" '$2 !~ p' "$STAGE_WORK/$n.syms" > "$STAGE_WORK/$n.cut"
    mv "$STAGE_WORK/$n.cut" "$STAGE_WORK/$n.syms"
  done
}

# stubs_libstdcxx: usr/include/c++/4.2.1 and libstdc++.6.0.9.tbd (with libstdc++.6.tbd and libstdc++.tbd)
# from the project libstdcxx.  Its Xcode project links the dylib with exports/libstdcxx-<arch>.exp
# (EXPORTED_SYMBOLS_FILE): one mangled name per line, the same names for i386 and x86_64;
# armv6 and armv7 (iOS 4.2, libstdcxx-53.4) have lists of their own.
stubs_libstdcxx() {
  local a f
  echo "libstdc++ headers and stub"
  copy_tree "$SRC/libstdcxx/include/c++/4.2.1" "$STAGE_INC/c++/4.2.1"
  # <cxxabi.h>: libc++abi's, as in usr/include of the other releases' libc++ (libstdc++ has none; the <stdexcept> of
  # libstdcxx-104.1 includes it).  iOS 4.2 has no libc++abi, and no header of libstdcxx-53.4 includes <cxxabi.h>.
  ! has_libcxx || cp "$SRC"/llvm-project/libcxxabi/include/{cxxabi.h,__cxxabi_config.h} "$STAGE_INC/"
  : > "$STAGE_WORK/libstdcxx.syms"
  for a in $TBD_ARCHS; do
    case $a in
      x86_64) f=$SRC/libstdcxx/exports/libstdcxx-.exp;;
      i386) f=$SRC/libstdcxx/exports/libstdcxx-i386.exp;;
      armv6|armv7) f=$SRC/libstdcxx/exports/libstdcxx-$a.exp;;
      *) die "libstdc++ has no export list for $a";;
    esac
    grep -v '^[[:space:]]*#' "$f" | awk 'NF { print $1 }' | LC_ALL=C sort -u | awk -v a="$a" '{ print a " " $0 }' >> "$STAGE_WORK/libstdcxx.syms"
  done
  require_lines "$STAGE_WORK/libstdcxx.syms" 3000 "too few symbols in the export lists of libstdcxx"
  # the operators new and delete are weak definitions (src/new_op*.cc, src/del_op*.cc), as in libc++abi
  grep -E ' __Z(nw|na|dl|da)' "$STAGE_WORK/libstdcxx.syms" > "$STAGE_WORK/libstdcxx-weak.syms"
  mk_lib_tbd libstdc++.6.0.9 "$STAGE_LIB/libstdc++.6.0.9.tbd" "$STAGE_WORK/libstdcxx.syms" --weak-symbols "$STAGE_WORK/libstdcxx-weak.syms"
  ln -sf libstdc++.6.0.9.tbd "$STAGE_LIB/libstdc++.6.tbd"
  ln -sf libstdc++.6.tbd "$STAGE_LIB/libstdc++.tbd"
}
