# SPDX-License-Identifier: GPL-2.0-only
# availability-extra.dsl -- macOS releases after the last one that Apple's
# public AvailabilityVersions tags (AvailabilityVersions-151 and later) list
# (macOS 14.3).  Written for the open SDK; it contains only version numbers,
# which are public facts, and no text or data of any SDK made by Apple.
# The file continues the DSL of AvailabilityVersions (same syntax, see its
# README.md): helpers/avail_dsl.py appends it to the DSL of the
# AvailabilityVersions tag and cuts the result after the macOS version of the
# SDK that is built.  The DSL data and the generator are Apple's (APSL 2.0);
# this file may be used under the same license.
#
# Sources of the numbers
#  * macOS 14.4 ... 15.0 and visionOS 1.1/2.0: the lines of
#    AvailabilityVersions-138.7/availability.dsl (the macOS 14.3 release)
#    that sit behind its "#ifndef __OPENSOURCE__".
#  * The pairing of a macOS release with the iOS, tvOS, watchOS and visionOS
#    releases that shipped with it: the column SDK of "Xcode Support"
#    (https://developer.apple.com/support/xcode/, Xcode 15.4, 16 to 16.4 and
#    26 to 26.5); for macOS 14.6, 14.7, 15.3, 15.6, 15.7 and 26.3, whose SDK
#    no Xcode has, Apple's security releases (https://support.apple.com/100100).
#  * DriverKit: the same column of "Xcode Support".  It names none for the
#    releases without an SDK, and 25.1 for the SDK of macOS 26.2.  The values
#    of macOS 14.6 (23.6), 15.3 (24.3), 15.6 (24.6), 26.2 (25.2) and 26.3
#    (25.3) are chosen: the Darwin version of the release, as in Apple's DSL
#    up to macOS 14.3.  macOS 14.7 and 15.7 have no driverkit line.
#  * bridgeOS: no lines (a choice).  The DSL has 8.4 and 9.0 behind its
#    "#ifndef __OPENSOURCE__" (macOS 14.4 and 15.0) and no source has the later
#    ones, so the versions stay at those of the public part (up to 8.3); the
#    SDK headers depend on them only through the __BRIDGEOS_* macros.
#  * Darwin versions: the release manifests of distribution-macOS (xnu tags)
#    and the table in OSXCross' build.sh.
#  * macOS 16.0, iOS and tvOS 19.0, watchOS 12.0, visionOS 3.0: the numbers
#    that come before the year-based releases of 2025 (26.0 on all
#    platforms) and that tools still accept for them.  LLVM 21.1.8,
#    llvm/lib/TargetParser/Triple.cpp, Triple::getCanonicalVersionForOS and
#    Triple::getiOSVersion: "macOS 16 is canonicalized to macOS 26", "tvOS 19
#    corresponds to ios26", "visionOS 3 corresponds to ios 26+", "watchOS 12
#    corresponds to ios 26".
# A "set" line (the dyld version sets of Apple's DSL) is not written: the DSL
# has only those up to fall_2024, and only private dyld headers use them.
# Every release is one group: the macOS line, then the other platforms.

version     macos               14.4
version     ios                 17.4
version     tvos                17.4
version     watchos             10.4
version     driverkit           23.4
version     visionos            1.1
version     macos               14.5
version     ios                 17.5
version     tvos                17.5
version     watchos             10.5
version     driverkit           23.5
version     visionos            1.2
version     macos               14.6
version     ios                 17.6
version     tvos                17.6
version     watchos             10.6
version     driverkit           23.6
version     visionos            1.3
version     macos               14.7
version     ios                 17.7
version     macos               15.0
version     ios                 18.0
version     tvos                18.0
version     watchos             11.0
version     driverkit           24.0
version     visionos            2.0
version     macos               15.1
version     ios                 18.1
version     tvos                18.1
version     watchos             11.1
version     driverkit           24.1
version     visionos            2.1
version     macos               15.2
version     ios                 18.2
version     tvos                18.2
version     watchos             11.2
version     driverkit           24.2
version     visionos            2.2
version     macos               15.3
version     ios                 18.3
version     tvos                18.3
version     watchos             11.3
version     driverkit           24.3
version     visionos            2.3
version     macos               15.4
version     ios                 18.4
version     tvos                18.4
version     watchos             11.4
version     driverkit           24.4
version     visionos            2.4
version     macos               15.5
version     ios                 18.5
version     tvos                18.5
version     watchos             11.5
version     driverkit           24.5
version     visionos            2.5
version     macos               15.6
version     ios                 18.6
version     tvos                18.6
version     watchos             11.6
version     driverkit           24.6
version     visionos            2.6
version     macos               15.7
version     ios                 18.7
version     macos               16.0
version     ios                 19.0
version     tvos                19.0
version     watchos             12.0
version     visionos            3.0
version     macos               26.0
version     ios                 26.0
version     tvos                26.0
version     watchos             26.0
version     driverkit           25.0
version     visionos            26.0
version     macos               26.1
version     ios                 26.1
version     tvos                26.1
version     watchos             26.1
version     driverkit           25.1
version     visionos            26.1
version     macos               26.2
version     ios                 26.2
version     tvos                26.2
version     watchos             26.2
version     driverkit           25.2
version     visionos            26.2
version     macos               26.3
version     ios                 26.3
version     tvos                26.3
version     watchos             26.3
version     driverkit           25.3
version     visionos            26.3
version     macos               26.4
version     ios                 26.4
version     tvos                26.4
version     watchos             26.4
version     driverkit           25.4
version     visionos            26.4
version     macos               26.5
version     ios                 26.5
version     tvos                26.5
version     watchos             26.5
version     driverkit           25.5
version     visionos            26.5
