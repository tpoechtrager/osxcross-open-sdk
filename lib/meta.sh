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

step_meta() {
  log "Meta"
  local V=$SDK_VERSION M=$STAGE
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
  echo "SystemVersion.plist"
  cat > "$M/System/Library/CoreServices/SystemVersion.plist" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
	<key>ProductBuildVersion</key>
	<string>${BUILD_VERSION:-}</string>
	<key>ProductName</key>
	<string>macOS</string>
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
  local sq=
  [ "$VARIANT" = core ] || sq="sqlite_url=$SQLITE_URL sqlite_sha256=$SQLITE_SHA256"
  echo "OpenSDK.json"
  # shellcheck disable=SC2086
  python3 -I "$HELPERS/write_open_sdk_json.py" "$M/OpenSDK.json" "$STAGE_WORK/projects.tsv" \
    --own-files "$DATA/own-files.txt" --own-headers "$DATA/headers" \
    generator_commit="$GENERATOR_COMMIT" \
    macos_version="$V" macos_release="$MACOS_REL" variant="$VARIANT" libcxx="$LIBCXX_VERSION" $sq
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
