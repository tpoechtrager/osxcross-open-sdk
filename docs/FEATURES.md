# What the Open SDK can do

What works with the Open SDK (the full SDK, where an item does not say otherwise), what does not, and its known limits.
Back to the [README](../README.md).

- [What works](#what-works)
- [Other platforms (experimental)](#other-platforms-experimental)
- [What does not work](#what-does-not-work)
- [Known limits](#known-limits)

## What works

- **Languages:** C, C++, Objective-C and Swift (without Foundation).
- **GCC:** OSXCross `build_gcc.sh` builds GCC with its own libstdc++, for C, C++ and Fortran.
- The core SDKs of macOS 10.9 to 10.13 also build 32-bit (i386) programs and have libstdc++ of GCC 4.2.1  
  (`-stdlib=libstdc++`), as Apple's SDKs of that time. The SDK of iOS 4.2 has libstdc++ too.
- Programs for older macOS releases, as with Apple's SDKs: down to 10.6 with the Open SDKs of macOS 10.9 to 10.15,  
  10.9 with those of 11.3 and 12.3, 10.13 with those of 13.3 to 15.5, and 11.0 with those of 26.0 and 26.5 (arm64: 11.0).
- The C library, POSIX, Mach, `pthreads`, `libdispatch`, blocks.
- Libraries of `/usr/lib`: `zlib`, `bzip2`, `expat`, `libffi`, `libedit` (with the readline layer),  
  `libxml2`, `libxslt`, `sqlite3`, `liblzma` (stub only, without `lzma.h`), `libcurl`, `libarchive`, `libpcap`,  
  `OpenPAM`, `ncurses`, `libiconv`, `libresolv`, `CommonCrypto`, the launchd API, `dns_sd`.
- `os_log` (`<os/log.h>`): the messages appear in the unified log of macOS, see [DETAILS.md](DETAILS.md#headers-written-for-this-sdk).  
  Signposts, activities and `os_trace` compile and run but record nothing.
- The frameworks `CoreFoundation`, `DiskArbitration`, `SystemConfiguration`, `Security` (including `SecureTransport`)  
  and `IOKit` (`IOKitLib`, power sources, power management and the device families `storage`, `hid`,  
  `hidsystem`, `graphics`, `i2c`, `ndrvsupport`, `serial` and `usb`).
- XPC (`<xpc/xpc.h>`): the documented C interface up to macOS 12.0 and sessions, listeners and rich errors (13.0, 14.0), see [DETAILS.md](DETAILS.md#headers-written-for-this-sdk).
- File System Events (`<CoreServices/CoreServices.h>`, the only headers of `CoreServices`), see [DETAILS.md](DETAILS.md#headers-written-for-this-sdk).
- `CGFloat`, `CGPoint`, `CGSize`, `CGVector`, `CGRect`, `CGAffineTransform` and their functions  
  (`<CoreGraphics/CoreGraphics.h>`, only this part of `CoreGraphics`), see [DETAILS.md](DETAILS.md#headers-written-for-this-sdk).
- Link stubs without headers of `Foundation`, `CoreGraphics` (except the part above), `AppKit`, `CoreText`, `CoreVideo`, `QuartzCore`, `Metal`,  
  `CoreAudio`, `AudioToolbox`, `ApplicationServices` (with `ColorSync`), `Carbon`, `WebKit`,  
  `UniformTypeIdentifiers`, `OpenDirectory`, `AVFoundation`, `CoreMedia`, `ImageIO`, `Vision`, `MetalKit`,  
  `CoreMIDI`, `CoreBluetooth`, `ScreenCaptureKit` (from macOS 12.3), `UserNotifications`, `CoreLocation`,  
  `LocalAuthentication` and `ServiceManagement`:  
  the C functions and constants of Apple's documentation, for languages and crates that declare what they use themselves  
  (Rust: `winit`, `wgpu`, `cpal`, `enigo`, `global-hotkey`, `xcap`, `nokhwa`, `macroquad`), see [DETAILS.md](DETAILS.md#stub-libraries-tbd) and [TESTED.md](TESTED.md).
- `Cocoa.framework`: the umbrella, a stub that re-exports `AppKit` and `Foundation` (`-framework Cocoa`; no headers, no `CoreData`).
- Every framework has the layout of a framework bundle: `Name.framework/Versions/<V>/Name.tbd` (the path of its install name),  
  `Versions/Current` and links `Name.tbd`, `Headers` and `Modules` at the top.
- `OpenGL.framework`: the headers `gl.h` (legacy, up to 2.1), `gl3.h` (core, 3.2 to 4.1), `glext.h`, `gl3ext.h`, `gltypes.h` and the CGL headers  
  (`OpenGL.h`, `CGLTypes.h`, `CGLCurrent.h`, `CGLDevice.h`, `CGLIOSurface.h`, `CGLRenderers.h`), and the link stub.  
  The OpenGL part is made from the Khronos Registry's `gl.xml`; the CGL part from open projects that declare it.  
  A program makes a CGL context without a window, draws into a framebuffer object and reads the pixels back  
  (see [DETAILS.md](DETAILS.md#openglframework) and [TESTED.md](TESTED.md)).
- The sanitizer runtimes of compiler-rt build against the full SDK of macOS 26.5: `asan`, `ubsan`, `lsan`, `tsan`, `rtsan`, `tysan`.
  The SDKs of macOS 11.3 to 26.0 have the same private functions that they call, except `_dyld_get_dyld_header`,
  which the runtimes import weakly.

**Tested projects.** Open source projects built with the full Open SDK of macOS 26.5 for x86_64 and arm64 include  
`zlib`, `curl`, `git`, `cmake`, `sqlite`, `bash`, `coreutils`, `fmt`, `redis`, `LLVM/Clang` and `cctools-port`.  
The x86_64 builds ran on macOS 26.0. The full list and what each build needed is in [TESTED.md](TESTED.md).

## Other platforms (experimental)

`--platform` builds core SDKs of iOS, tvOS, watchOS and visionOS, their simulators, and SDKs of iOS 10.3 and 4.2  
for 32-bit ARM. What they are for and their limits: [PLATFORMS.md](PLATFORMS.md#ios-tvos-watchos-and-visionos-experimental).

## What does not work

- **`Foundation`, `AppKit`** and all other frameworks: there is no public source for their headers;  
  `#import <Foundation/Foundation.h>` fails. Objective-C classes are not in the stubs.
- Rust crates that compile C or Objective-C against the headers of these frameworks, and frameworks  
  without a stub (`CoreData`, `GameController`, `IOSurface`, ...).
- `OpenGL.framework`: no GLU (`glu.h`), no extensions except those that Apple's guide for Mac names ([SOURCES.md](SOURCES.md#openglframework)),  
  no renderer IDs except the software renderer, no `NSOpenGL*` (AppKit).
- Swift with `Foundation`, `import Darwin` (no module maps except the one of `CoreFoundation`).
- `libbsm`, the other `IOKit` device families (`storage/ata`, `network`, ...) and the headers of `CoreServices` except File System Events.
- The headers of `CoreGraphics` except `CGBase.h`, `CGGeometry.h` and `CGAffineTransform.h`: `<CoreGraphics/CoreGraphics.h>` includes only these three  
  (no `CGContext`, `CGColor`, `CGPath`, ...).
- `IOKit/hidsystem/IOHIDEventSystemClient.h` and `IOHIDServiceClient.h`: no open source defines their functions  
  (see [SOURCES.md](SOURCES.md#iokit-device-families)).
- The flags of XPC sessions and listeners, the peer requirements (14.4) and the parts of XPC that have no public value  
  (see [SOURCES.md](SOURCES.md#xpcxpch-and-its-symbols)).

## Known limits

### macOS 10.9 to 10.15 (core)

Each of these SDKs is made from Apple's open source code of the last update of its release
(10.9.5, 10.10.5, 10.11.6, 10.12.6, 10.13.6, 10.14.6, 10.15.6; [SOURCES.md](SOURCES.md#manifests)). Compared with Apple's SDKs:

- **libc++ is newer than the one on these Macs** (LLVM 16). The compiler stops you from using what the Mac's libc++
  lacks, for example `<filesystem>`, which needs macOS 10.15. For 10.9 to 10.11 and 10.15 there is no public list of what
  their libc++ had: there, a program can still link a newer function and then stop at start ([SOURCES.md](SOURCES.md#symbols-of-libc-and-libcabi)).
- **What does not link:** the sanitizers (`-fsanitize=address`, ...) and a few rare functions, because the
  open sources of these releases do not show them. In macOS 10.9 to 10.13 there is no `os/log.h`
  (the open sources of these releases do not show the functions that `os_log` calls; 10.14 and 10.15 have it).
- **Some parts are newer than the release:** where Apple published no code of the release, the next published version is
  used (libplatform, libmalloc, libpthread, Libm, AvailabilityVersions; [SOURCES.md](SOURCES.md#manifests)).
  You only notice it if you use a function that came later: it links, but the old Mac does not have it.

### macOS 10.14 and 10.15 (full)

In addition to the limits of the core SDKs (above):

- **Some parts are the same as in the newer releases**, because Apple published nothing older:
  CoreFoundation (see [All releases](#all-releases)), the USB headers of IOKit, launchd, and the serial headers of IOKit in 10.15.
  So a header can show a function that only a later macOS has. You cannot use it: the compiler warns that it is
  newer than the release, and the program usually does not link (launchd and the USB headers have declarations
  without availability attributes).
- **libpcap of 10.14** is that of macOS 10.12: Apple did not publish the one of 10.14.

### macOS 11.3 to 13.3

- **Some parts are newer than the release**, because Apple did not publish them for it: Libm, the `mach-o` headers of
  cctools, objc4 of 11.3 and libunwind of 12.3 and 13.3 (also in the core SDKs), and in the full SDKs CoreFoundation,
  the USB and serial headers of IOKit, launchd and libpcap of 11.3. So a header can show a function that only a later macOS
  has (for example the functions of libpcap 1.10 in 11.3). You cannot use it: the compiler warns that it is newer
  than the release, and the program usually does not link (launchd and the USB headers have declarations
  without availability attributes).
- **`dns_sd.h` of 13.3** is that of macOS 13.2: Apple's code of 13.3 has none.
- Headers that Apple's code of these releases does not have are missing (for example `IOKit/IOMapTypes.h` in 11.3).

### All releases

- **A program can link a function that the Mac does not have.** The link stubs list what the headers and the open
  sources show, and a few of those functions are missing in some macOS releases. Such a program builds, but stops at
  start with "symbol not found". Apple's SDK would refuse it at link time. Code that builds with Apple's SDK is not affected.
- **CoreFoundation is from 2018** (CF-1153.18, the last one Apple published), with the newer declarations of
  swift-corelibs-foundation (`CFNotificationCenter`, `CFAttributedString`, ISO 8601 date formatters, typed string
  constants such as `CFRunLoopMode`, nullability, ...). Newer functions that Apple documents but no open header declares
  (`CFStringTokenizer`, `CFURLEnumerator`, `CFFileDescriptor`, ...) can be linked, but you have to declare them yourself.
- **Version numbers of the stubs.** Where no public source names the version of a library or framework (`sqlite3`,
  Foundation, AppKit, Metal, ...), its stub has the lowest compatibility version. This only matters for
  tools that check those numbers.
- **arm64e and x86_64h** use the symbols of arm64 and x86_64.
- **`__DARWIN_NON_CANCELABLE=1`:** a program built with it does not link if it calls a function that Libc builds
  in a non-cancelable variant of its own (`usleep`, `waitpid`, ...): the open sources do not show these names.
