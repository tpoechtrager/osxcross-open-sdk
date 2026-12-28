# Details

Details of the Open SDK.

## Stub libraries (.tbd)

The SDK has no binaries: the libraries are text stubs (`.tbd`) that tell the linker which symbols exist.  
At run time macOS loads its own libraries.

- **`libSystem.B.tbd`** is made from
  - the declarations in the headers (clang AST), kept if the sources of the userland projects name them,
  - the alias lists of `Libc`, `libpthread`, `libplatform` and `libdispatch`,
  - the system call stubs that xnu's `create-syscalls.pl` makes,
  - the export lists of `Libm`, `CommonCrypto` and `launchd`,
  - for x86_64 the legacy names (`_select`, `_opendir`, ...),
  - the builtins of compiler-rt that macOS exports from libSystem
    ([SOURCES.md](SOURCES.md#compiler-rt-builtins-in-libsystembtbd)),
  - the private functions that the sanitizer runtimes of compiler-rt call, and those of the blocks runtime
    ([SOURCES.md](SOURCES.md#private-symbols-of-libsystem)),
  - the functions of libunwind without a header ([SOURCES.md](SOURCES.md#functions-of-libunwind-without-a-header)).

  Extra and excluded symbols are in `data/symbols/`, each with its source.
- **`libc++.1.tbd`, `libc++abi.tbd`**: LLVM's ABI lists of the release (macOS 10.12 to 10.14: only the names of LLVM 4.0.0's list; i386: derived from `libcxx/src`).  
  `operator new` and `operator delete` (except the four typed ones) are `weak-symbols`, so a program can replace them ([SOURCES.md](SOURCES.md#symbols-of-libc-and-libcabi)).
- **`libstdc++.6.0.9.tbd`** (macOS 10.9 to 10.13, iOS 4.2): the export lists of the project libstdcxx ([SOURCES.md](SOURCES.md#libstdc-gcc-421)).
- **The other libraries and frameworks**: the declarations in their headers and the export lists  
  of their projects.
- **Layout of the frameworks**: as in Apple's description of framework bundles, the files are in `Versions/<V>`  
  (`Name.framework/Versions/A/Name.tbd`, `Headers`, `Modules`), `Versions/Current` is a link to `<V>`, and the top level  
  has the links `Name.tbd`, `Headers` and `Modules` to `Versions/Current/...`.  
  `<V>` is the letter in the install name of `data/libraries.txt` (`Foundation` and `AppKit`: `C`, the others `A`).  
  The install name of every `.tbd` is the path of the file: a linker finds a re-exported library at its install name  
  plus `.tbd` below the SDK (ld64, `ld64.lld`). `tests/sdk-check.sh` checks it.
- **`Cocoa.tbd`**: the umbrella framework, only the `.tbd`: it re-exports `AppKit` and `Foundation`. Apple's documentation  
  names `Core Data` as the third framework that `Cocoa` imports; the SDK has none, so there is no re-export of it.  
  A program that links `-framework Cocoa` finds the symbols of the stubs of `AppKit` and `Foundation`.
- **`CoreFoundation.tbd`**: the declarations in its headers, and the symbols of newer APIs that Apple's documentation lists for macOS  
  and no header names (`data/symbols/doc/CoreFoundation.txt`), without their headers (`CFStringTokenizer`, `CFURLEnumerator`, ...).
- **`Foundation.tbd`, `CoreGraphics.tbd`, `AppKit.tbd`, `CoreText.tbd`, `CoreVideo.tbd`, `QuartzCore.tbd`, `Metal.tbd`,  
  `CoreAudio.tbd`, `AudioToolbox.tbd`, `ApplicationServices.tbd`, `Carbon.tbd`,  
  `WebKit.tbd`, `UniformTypeIdentifiers.tbd`, `OpenDirectory.tbd`, `AVFoundation.tbd`,  
  `CoreMedia.tbd`, `ImageIO.tbd`, `Vision.tbd`, `MetalKit.tbd`, `CoreMIDI.tbd`, `CoreBluetooth.tbd`,  
  `ScreenCaptureKit.tbd`, `UserNotifications.tbd`, `CoreLocation.tbd`, `LocalAuthentication.tbd`,  
  `ServiceManagement.tbd`** (no headers, except a part of those of `CoreGraphics`): the C functions and global data that  
  Apple's documentation lists for macOS up to the release of the SDK (`data/symbols/doc/`, made by  
  `tools/doc_symbols.py`; `ApplicationServices` has those of the modules Application Services and ColorSync),  
  two private functions that winit declares itself (`data/symbols/CoreGraphics-extra.txt`) and the keyboard layout,  
  Text Input Sources and hot key functions and constants that open Rust projects link from Carbon  
  (`data/symbols/Carbon-extra.txt`; `Carbon` has nothing else).  
  No Objective-C classes (`_OBJC_CLASS_$_...`): the crates that were tested look them up at run time.
- **`OpenGL.tbd`**: the commands of OpenGL 1.0 to 4.1 in `gl.xml`, the CGL functions and the extension functions of  
  `data/opengl/` (see [OpenGL.framework](#openglframework)).
- **`usr/lib/swift/*.tbd`** (optional Swift add-on, `OPEN_SDK_SWIFT_PKG`): the symbols and install names of the Swift runtime  
  libraries of swift.org's macOS package ([SOURCES.md](SOURCES.md#swift-runtime-stubs)).
- **Install names and versions** are in `data/libraries.txt`, with the project file that states each value;  
  `tools/check_libraries.py` checks them. A value without a public source is the lowest possible one.

## Headers written for this SDK

There is no open source header for these, so they are written for this SDK (0BSD; the sources of every  
name and value are in [SOURCES.md](SOURCES.md); `data/own-files.txt` lists every file of the SDK that  
the generator wrote, and `data/headers/` has these headers by their path in the SDK):

- `TargetConditionals.h`: the target macros of macOS, with the CPU taken from the compiler's predefined macros.
- `architecture/arm64/fenv.h`: the C99 interface only, with the bit positions from the Arm Architecture  
  Reference Manual.
- `os/log.h`: `os_log` and its variants work like the system's: the compiler's builtin  
  `__builtin_os_log_format` encodes the arguments, and the program calls the function of `libSystem` that  
  logs them. With a compiler without the builtin (GCC) the macros check their arguments and log nothing.  
  Read the messages with `log show --info --debug --predicate 'process == "name"'`; tested on macOS 26.0  
  (x86_64).
- `os/signpost.h`, `os/activity.h`, `os/trace.h`: stand-ins. A program that uses them builds, links and runs,  
  but nothing is recorded. The system's interface for them has no public source, so it is not used.
- `sysdir.h` (macOS 10.12 and later): the two functions, and the constants whose names have a public source: 10 directories and  
  the domains user, local, system and all ([SOURCES.md](SOURCES.md#sysdirh)).
- `xpc/xpc.h` (full SDK): the documented C interface of XPC up to macOS 12.0: objects, arrays, dictionaries,  
  connections, endpoints, `xpc_main`, transactions, event streams and activities; also `xpc_session` (13.0, 14.0),  
  `xpc_listener` and `xpc_rich_error` (14.0). In Objective-C the objects are  
  Objective-C objects, as with `libdispatch`. A message with reply over an anonymous connection ran on macOS 26.0 (x86_64);  
  a session to a Mach service that does not exist ended with an error that `xpc_rich_error_copy_description` describes.  
  The flags of sessions and listeners have no public value: the flag types are 64-bit integers and pass 0.  
  Not there: the peer requirements (14.4),  
  and `XPC_TYPE_*` for the types other than array, bool, connection, dictionary, endpoint, error and string  
  (use `xpc_type_get_name`), see [SOURCES.md](SOURCES.md#xpcxpch-and-its-symbols).
- `CoreFoundation.framework/Modules/module.modulemap` (full SDK): the module map of `CoreFoundation`,  
  for `@import CoreFoundation` and Swift ([SOURCES.md](SOURCES.md#corefoundationmodulemap-cfcompathin)).
- `libDER/DERItem.h` (full SDK, macOS releases before 26.5): only where xnu has no `EXTERNAL_HEADERS/libDER`  
  ([SOURCES.md](SOURCES.md#libderderitemh-libderlibder_configh)).
- `CoreServices/FSEvents.h` (full SDK): File System Events, the documented C interface; `CoreServices/CoreServices.h`  
  includes only it. The stub of `CoreServices` re-exports `CoreFoundation` (`reexported-libraries`):  
  a program that links only `-framework CoreServices` (`git`, `fswatch`) finds the CF functions too.  
  Besides the File System Events functions the stub has the C symbols of Apple's documentation (`data/symbols/doc/CoreServices.txt`), without headers.  
  A program that watches a directory ran on macOS 26.0 (x86_64), see [SOURCES.md](SOURCES.md#coreservicesfseventsh-and-its-symbols).
- `CoreGraphics/CGBase.h`, `CGGeometry.h` and `CGAffineTransform.h` (full SDK): `CGFloat`, `CGPoint`, `CGSize`, `CGVector`, `CGRect`, `CGRectEdge`,  
  `CGAffineTransform`, `CGAffineTransformComponents`, their constants and the documented functions on them.  
  `CoreGraphics/CoreGraphics.h` includes only these three, see [SOURCES.md](SOURCES.md#the-headers-of-coregraphics).

## Changes to the sources

Headers are installed with the projects' own scripts and Makefiles (xnu header lists, Libc `headers.sh`,  
`mach_install_mig.sh`, AvailabilityVersions, `unifdef`); headers that are only filtered with `unifdef`  
stay as they are. If the generator changes a header, it adds the line  
`Modified by osxcross-open-sdk (DATE): <what>` behind the license comment (APSL 2.0 section 2.2,  
Apache 2.0 section 4).  
`DATE` is the date of the generator commit, so the same commit gives the same headers.  
If the commit cannot be read (not a checkout, no `git`), it is the day of the build (UTC);  
the script warns, and the SDK is then not reproducible.

The changes:

- missing includes, a missing semicolon and `DYLD_EXCLAVEKIT_UNAVAILABLE`  
  in `mach-o/dyld.h`, `dyld_images.h`, `string_x86.h`;
- Libm's ARM `math.h` and `complex.h` are used for arm64 too, with the condition of the Intel variant  
  for `llrint` and `llround`; `__exp10`, `__sinpi`, `__cospi`, `__tanpi`, `__sincospi`, `__sincos` and their `float` variants are declared,  
  and arm64 gets `FP_FAST_FMA`, `FP_FAST_FMAF` and `HUGE` ([SOURCES.md](SOURCES.md#additions-to-mathh));  
  `fenv.h` gets a branch for arm64 that includes `architecture/arm64/fenv.h`;
- `mach/port.h` (macOS 26.4 and later) compiles with g++;
- the platform `bridgeos` is removed from availability annotations (GCC does not know it), in `usr/include`  
  and in the `Headers` of the frameworks (`Security`, `SystemConfiguration`);
- the SDKs of macOS 14.3 and older: the Mac Catalyst platform of the availability macros is named `macCatalyst`  
  (`iosmac` stays an alias), as in the DSL of later AvailabilityVersions tags; the DSL of AvailabilityVersions-138.7  
  names it `iosmac`, which GCC rejects (`API_UNAVAILABLE(macCatalyst)` in `Security`, `SystemConfiguration`,  
  `IOKit`, `DiskArbitration`), while Clang accepts both;
- CoreFoundation: includes of `CFMachPort.h`, `CFAttributedString.h` and `CFNotificationCenter.h`, a small block of macros in  
  `CFAvailability.h` (CF-1153.18 of 2018 lacks them), and declarations of newer public APIs from swift-corelibs-foundation  
  (`data/CF/`: two headers and a patch of `CFBase.h`, `CFBundle.h`, `CFDateFormatter.h`, `CFError.h`,  
  `CFNumberFormatter.h`, `CFURL.h`, `CFUserNotification.h`), and their typed string aliases (`CFLocaleKey`, `CFRunLoopMode`, ...),  
  `CFRunLoopRunResult`, typed anonymous enumerations and nullability (a second patch of 13 headers), each file marked;
- CommonCrypto: `<availability.h>` is written `<Availability.h>`;
- `IOKit/usb/USB.h`: the constants that the header of IOUSBFamily 560.4.2 lacks (device speeds, `USBReEnumerateOptions`,  
  hubs and notifications) are appended from `data/USBCompat.h.in` (see [SOURCES.md](SOURCES.md#iokit-device-families));
- the SDKs of macOS 14.3 and older (libc++ 16): `<format>` is no longer marked unavailable, so `<chrono>`  
  compiles with `-std=c++20`.

## Sources

- [SOURCES.md](SOURCES.md) names the public source of every value, including each key of `SDKSettings.json`.
- `data/manifests/` pins tag and commit of every project per macOS release.
- Releases that the public AvailabilityVersions does not know yet (after 14.3) come from  
  `data/availability-extra.dsl`, which names its sources.

## OpenGL.framework

- The step `frameworks` writes the headers with `helpers/write_opengl_headers.py` from `gl.xml` of the OpenGL Registry  
  (downloaded by the step `fetch`, pinned by commit and SHA-256 in `data/opengl/registry.txt`) and the lists of `data/opengl/`.  
  The headers are made at build time, not kept in `data/headers/`, so that no value is typed by hand and  
  the licenses stay separate: the files from `gl.xml` are Apache-2.0, the CGL headers 0BSD.
- `gl.h` and `gl3.h` may be included in the same file: their macros and prototypes agree.  
  A prototype in `gl.h` or `gl3.h` needs no `GL_GLEXT_PROTOTYPES`.
- A program that creates a context without a window uses `CGLChoosePixelFormat` with `kCGLPFAOpenGLProfile`  
  (`kCGLOGLPVersion_Legacy`, `_3_2_Core`, `_GL4_Core`), and for the software renderer `kCGLPFARendererID` with  
  `kCGLRendererGenericFloatID`; see `tests/programs/opengl.c`.

## Licenses in the SDK

- Apple's open source projects: mostly APSL 2.0; `libdispatch`, `launchd` and `mDNSResponder` Apache 2.0;  
  others BSD, MIT or zlib (parts of `Libc`, `libarchive`, `libpcap`, OpenPAM, `expat`, `libffi`, `libxml2`, `curl`, `zlib`).
- `libstdc++` headers (macOS 10.9 to 10.13, iOS 4.2): GPL 2 or later with the libstdc++ runtime exception (GCC 4.2.1; the text is in the licenses of the SDK);
- `libc++` and `libunwind`: Apache 2.0 with LLVM exceptions; `sqlite3`, `liblzma`: public domain.
- Files written for the SDK (`data/own-files.txt`: `TargetConditionals.h`, `os/log.h`, `xpc/xpc.h`,  
  `CoreServices/FSEvents.h`, `CoreGraphics/CoreGraphics.h`, the `.tbd` stubs, the settings, ...): 0BSD.

`usr/share/licenses/open-sdk/<project>/` has the full license texts of each project, and `LICENSES.md` names  
project, tag, license and the SDK files that come from it. A project without a license file gets the notice block  
of its headers, or the published text of its license (`launchd`: the Apache License 2.0 of apache.org).
