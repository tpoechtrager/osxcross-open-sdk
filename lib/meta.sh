#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# SDKSettings, SystemVersion, license files.
# Sourced by make-open-sdk.sh; not meant to be run on its own.

# ---------------------------------------------------------------------------
# Metadata and licenses (the tarball: lib/tarball.sh)
# ---------------------------------------------------------------------------
# meta_version_map V IOSV: the "VersionMap" of SDKSettings.json for macOS V (10.15 or later), whose iOS version is
# IOSV.  Every key appears once: the JSON reader of clang keeps the last value of a repeated key.  10.15, the first
# release with Mac Catalyst, is 13.1 (clang's minimum, docs/SOURCES.md), whatever the iOS version of the release is.
meta_version_map() {
  local V=$1 IOSV=$2 a='"10.15": "13.1"' b='"13.1": "10.15"'
  if [ "$V" != 10.15 ]; then
    a="$a, \"$V\": \"$IOSV\""
    b="$b, \"$IOSV\": \"$V\""
  fi
  printf '  "VersionMap": {\n    "macOS_iOSMac": {%s},\n    "iOSMac_macOS": {%s}\n  },' "$a" "$b"
}

# meta_json_list ARCH...: the architectures as the inside of a JSON list ("arm64", "x86_64")
meta_json_list() {
  local a out="" sep=""
  for a in "$@"; do out="$out$sep\"$a\""; sep=", "; done
  echo "$out"
}

# meta_ios_settings (also watchOS and xrOS): SDKSettings.json of an iOS SDK (experimental).  The keys are those that clang's
# DarwinSDKInfo.cpp and OSXCross read (see step_meta): CanonicalName, DisplayName, Version, MaximumDeploymentTarget
# and SupportedTargets.<platform>.Archs, .LLVMTargetTripleSys, .LLVMTargetTripleVendor, .MinimumDeploymentTarget.
# The platform name (iphoneos, iphonesimulator) and the environment "simulator" are those of the clang triples
# (arm64-apple-ios13.0-simulator); the VersionMap of Mac Catalyst is left out.  Chosen: the architectures.
meta_ios_settings() {
  local V=${PLAT_VERSION:-$SDK_VERSION} name archs env="" sys=ios vmap="" note=""
  case $PLATFORM in
    iphoneos) name="iPhoneOS"; archs='"arm64", "arm64e"'
      if [ -n "${IOS_VERSION:-}" ]; then archs=$(meta_json_list $TBD_ARCHS); note=", headers of iOS $SDK_VERSION"; case $IOS_VERSION in 4.*) note="$note, for compiler tests";; esac; fi;;
    iphonesimulator) name="iPhoneSimulator"; archs='"x86_64", "arm64"'; env=$',\n      "LLVMTargetTripleEnvironment": "simulator"';;
    # tvOS, watchOS, xrOS (the OS of the clang triple: tvos, watchos, xros); the architectures are chosen
    appletvos) name="AppleTVOS"; sys=tvos; archs=$(meta_json_list $TBD_ARCHS);;
    appletvsimulator) name="AppleTVSimulator"; sys=tvos; archs=$(meta_json_list $TBD_ARCHS)
      env=$',\n      "LLVMTargetTripleEnvironment": "simulator"';;
    watchos) name="WatchOS"; sys=watchos; archs=$(meta_json_list $TBD_ARCHS);;
    watchsimulator) name="WatchSimulator"; sys=watchos; archs=$(meta_json_list $TBD_ARCHS)
      env=$',\n      "LLVMTargetTripleEnvironment": "simulator"';;
    xros) name="XROS"; sys=xros; archs=$(meta_json_list $TBD_ARCHS);;
    xrsimulator) name="XRSimulator"; sys=xros; archs=$(meta_json_list $TBD_ARCHS)
      env=$',\n      "LLVMTargetTripleEnvironment": "simulator"';;
  esac
  # tvOS, watchOS, xrOS: Clang (SemaDeclAttr.cpp; for xrOS in 23.1.6, not yet in 21.1.8) takes the availability of a declaration that names iOS but not
  # this platform from that of iOS, with the versions of VersionMap.iOS_<platform> (DarwinSDKInfo.cpp reads every
  # iOS_<os> key).  Without the map, visionOS is unavailable for it (xnu's <sys/_types/_fd_def.h> would not compile),
  # and Clang computes a watchOS version from the iOS version by a rule that does not fit watchOS 26.  The pairs are
  # those of the groups of the DSL of AvailabilityVersions.
  local mapkey="" mapdsl=""
  case $PLATFORM in
    appletv*) mapkey=iOS_tvOS mapdsl=tvos;;
    watch*) mapkey=iOS_watchOS mapdsl=watchos;;
    xr*) mapkey=iOS_xrOS mapdsl=visionos;;
  esac
  if [ -n "$mapkey" ]; then
    printf -v vmap '  "VersionMap": {\n    "%s": {%s}\n  },\n' "$mapkey" \
      "$(python3 -I "$HELPERS/avail_dsl.py" --platform-map "$STAGE/avail-src/availability.dsl" "$mapdsl")"
  fi
  # armv6: Clang (Darwin.cpp) compiles for armv6k (its default CPU mpcore) and Clang 23 warns when no entry of
  # SupportedTargets has the arch of the triple (DarwinSDKInfo.cpp reads the Archs of every entry).  An entry of its
  # own keeps the Archs of iphoneos those of the libraries.
  local variant=""
  case " $TBD_ARCHS " in *" armv6 "*)
    printf -v variant ',\n    "%s-armv6k": {\n      "Archs": ["armv6k"],\n      "LLVMTargetTripleSys": "%s",\n      "LLVMTargetTripleVendor": "apple"\n    }' "$PLATFORM" "$sys";;
  esac
  cat > "$STAGE/SDKSettings.json" <<EOF
{
  "CanonicalName": "$PLATFORM$V",
  "DisplayName": "$name $V (open source SDK$note)",
  "Version": "$V",
  "OpenSDKGeneratorCommit": "$GENERATOR_COMMIT",
  "DefaultDeploymentTarget": "$V",
  "MaximumDeploymentTarget": "$V.99",
$vmap  "SupportedTargets": {
    "$PLATFORM": {
      "Archs": [$archs],
      "LLVMTargetTripleSys": "$sys",
      "LLVMTargetTripleVendor": "apple"$env,
      "MinimumDeploymentTarget": "$MIN_DEPLOYMENT_TARGET"
    }$variant
  }
}
EOF
}

step_meta() {
  log "Meta"
  local V=${PLAT_VERSION:-$SDK_VERSION} M=$STAGE
  mkdir -p "$M/System/Library/CoreServices" "$M/usr/share/licenses/open-sdk"
  # GCC does not know the platform bridgeos in availability attributes; the
  # public headers of an SDK do not name it either (usr/include and the headers
  # of the frameworks: Security, SystemConfiguration).
  local scrub_dirs=("$M/usr/include") fw
  for fw in "$M"/System/Library/Frameworks/*.framework/Versions/*/Headers; do
    case $fw in */Versions/Current/*) continue;; esac   # the link to the version that the loop has
    [ -d "$fw" ] && scrub_dirs+=("$fw")   # (the pattern stays as it is if there are no frameworks: core)
  done
  quiet python3 -I "$HELPERS/scrub_platforms.py" "$NOTICE_DATE" "${scrub_dirs[@]}"   # (it prints a count)
  # ProductName: "macOS"; "iOS" for an iOS SDK (a choice: no public source names the value of Apple's SDK, and the
  # name is not read by clang or by OSXCross)
  local PRODUCT_NAME=macOS
  case $PLATFORM in
    iphone*) PRODUCT_NAME=iOS;;
    appletv*) PRODUCT_NAME=tvOS;;
    watch*) PRODUCT_NAME=watchOS;;
    xr*) PRODUCT_NAME=visionOS;;
  esac
  echo "SystemVersion.plist"
  cat > "$M/System/Library/CoreServices/SystemVersion.plist" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
	<key>ProductBuildVersion</key>
	<string>${BUILD_VERSION:-}</string>
	<key>ProductName</key>
	<string>$PRODUCT_NAME</string>
	<key>ProductVersion</key>
	<string>$V</string>
</dict>
</plist>
EOF
  echo "SDKSettings.plist"
  cat > "$M/SDKSettings.plist" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
	<key>OpenSDKGeneratorCommit</key>
	<string>$GENERATOR_COMMIT</string>
	<key>Version</key>
	<string>$V</string>
</dict>
</plist>
EOF
  # SDKSettings.json has only the keys that a program reads (docs/SOURCES.md
  # names the reader of every key):
  #   clang, clang/lib/Basic/DarwinSDKInfo.cpp: CanonicalName (the platform
  #   "macosx"), DisplayName, Version, MaximumDeploymentTarget (required),
  #   DefaultDeploymentTarget (at the top level; required since LLVM commit 901817e3a9,
  #   LLVM 23.1.6 does not read it),
  #   VersionMap.macOS_iOSMac and .iOSMac_macOS (Mac Catalyst availability),
  #   SupportedTargets.macosx.Archs, .LLVMTargetTripleVendor, .LLVMTargetTripleSys
  #   OSXCross, wrapper/src/target.cpp (readSDKInfo): Version, DisplayName,
  #   CanonicalName, MaximumDeploymentTarget, SupportedTargets.macosx.MinimumDeploymentTarget
  #   (--min-deployment-target, default: the column min-target of data/releases.txt)
  #   OpenSDKGeneratorCommit: no program reads it; the commit of this repository
  #   (with "-modified" if tracked files have changes, or "unknown"), the same key in
  #   SDKSettings.plist, and in OpenSDK.json
  # (no VersionMap before 10.15: Mac Catalyst starts with macOS 10.15, and Clang reads the map only for it)
  local IOSV VERSION_MAP=
  if ! version_lt "$V" 10.15; then
    IOSV=$(python3 -I "$HELPERS/avail_dsl.py" --ios-version "$STAGE/avail-src/availability.dsl" "$V")
    VERSION_MAP=$(meta_version_map "$V" "$IOSV")$'\n'
  fi
  local ARCHS_JSON='"arm64", "arm64e", "x86_64", "x86_64h"'
  case " $TBD_ARCHS " in
    *" i386 "*) ARCHS_JSON='"i386", "x86_64", "x86_64h"';;
    *" arm64 "*) ;;
    *) ARCHS_JSON='"x86_64", "x86_64h"';;
  esac
  echo "SDKSettings.json"
  if [ "$PLATFORM" != macosx ]; then
    meta_ios_settings
  else
  cat > "$M/SDKSettings.json" <<EOF
{
  "CanonicalName": "macosx$V",
  "DisplayName": "macOS $V (open source SDK)",
  "Version": "$V",
  "OpenSDKGeneratorCommit": "$GENERATOR_COMMIT",
  "DefaultDeploymentTarget": "$V",
  "MaximumDeploymentTarget": "$V.99",
$VERSION_MAP  "SupportedTargets": {
    "macosx": {
      "Archs": [$ARCHS_JSON],
      "LLVMTargetTripleSys": "macos",
      "LLVMTargetTripleVendor": "apple",
      "MinimumDeploymentTarget": "$MIN_DEPLOYMENT_TARGET"
    }
  }
}
EOF
  fi
  # full license texts of every project that contributes to the SDK
  rm -rf "$M/usr/share/licenses/open-sdk"; mkdir -p "$M/usr/share/licenses/open-sdk"
  local lic_variant=$VARIANT swl=
  if [ -d "$M/usr/lib/swift" ] && [ -f "$WORK/swiftpkg/payload/usr/share/swift/LICENSE.txt" ]; then
    lic_variant=swift; swl=$WORK/swiftpkg/payload/usr/share/swift/LICENSE.txt
  fi
  echo "license texts"
  quiet python3 -I "$HELPERS/write_licenses.py" "$SRC" "$M/usr/share/licenses/open-sdk" "$lic_variant" \
    "$DATA/licenses/0BSD.txt" --apache-license "$DATA/licenses/Apache-2.0.txt" --scl-license "$DATA/licenses/swift-corelibs-foundation-LICENSE.txt" --sqlite "$(sqlite_dir)" \
    --own-files "$DATA/own-files.txt" --own-headers "$DATA/headers" --sdk "$M" \
    --manifest-projects "$(echo "$PROJECTS" | awk '{ print $1 }' | tr '\n' ' ')" \
    ${swl:+--swift-license "$swl"} --projects-out "$STAGE_WORK/projects.tsv"   # (it prints a count)
  local sq='' cxx=$LIBCXX_VERSION
  has_libcxx || cxx=
  [ "$VARIANT" = core ] || sq="sqlite_url=$SQLITE_URL sqlite_sha256=$SQLITE_SHA256"
  echo "OpenSDK.json"
  # shellcheck disable=SC2086
  python3 -I "$HELPERS/write_open_sdk_json.py" "$M/OpenSDK.json" "$STAGE_WORK/projects.tsv" \
    --own-files "$DATA/own-files.txt" --own-headers "$DATA/headers" \
    generator_commit="$GENERATOR_COMMIT" \
    macos_version="$SDK_VERSION" macos_release="$MACOS_REL" variant="$VARIANT" libcxx="$cxx" $sq
  echo "README.LICENSE.txt"
  cat > "$M/README.LICENSE.txt" <<'EOF'
This SDK was built by osxcross-open-sdk (make-open-sdk.sh) from open source
code only. It is not Apple's SDK and contains no component of one: no part
of it was taken or derived from an SDK made by Apple. Every header and stub
library comes from the published source code of Apple's open source releases
(github.com/apple-oss-distributions), LLVM (libc++), sqlite.org, xz
(liblzma) and, with the Swift add-on, swift.org, or was written for this SDK.

OpenSDK.json lists the generator and the tag and commit of every project.
The license texts of all projects that the SDK contains, and a list of
which files come from which project, are in usr/share/licenses/open-sdk/
(start with LICENSES.md). The files that were written for this SDK are under
the BSD Zero Clause License (usr/share/licenses/open-sdk/own-files-0BSD/).
EOF
  stage_mark_set min-deployment-target "$MIN_DEPLOYMENT_TARGET"
}
