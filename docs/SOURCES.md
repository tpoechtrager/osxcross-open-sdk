# Sources

Nothing in this repository or in an Open SDK made by it comes from an SDK made by  
Apple or from a binary of Apple's.

Every table, list and number below has a public source. "Tested against" a  
real SDK or a real macOS is a test result (it works or it does not), never a source.

"Checked on macOS 27.3" means: a public source has the name or the value, but does not say whether it holds for  
the system or the architecture. A test program on that macOS decided this.

Where no public source gives a value, the generator chooses a cautious one (for example the lowest possible version).  
Such values are listed under "Chosen by the generator"; none of them is read from an SDK or a binary of Apple's.

"apple-oss" before a project (apple-oss Libc, apple-oss libiconv) means the project of Apple's open source releases,  
[github.com/apple-oss-distributions/\<name\>](https://github.com/apple-oss-distributions), at the tag that `data/manifests/` names for the macOS release,  
not the project of the same name elsewhere (FreeBSD's Libc, GNU libiconv).  
Projects that only Apple has (xnu, dyld, Libsystem, IOKitUser, AvailabilityVersions, ...) are always those.

**Libraries (`.tbd`)**

| What | Public source |
|---|---|
| Install names and versions of the `.tbd`s | The project files named in `data/libraries.txt` ([details](#install-names-and-versions-of-the-tbds)) |
| Symbols of `libSystem.B.tbd` | Headers, alias lists, system calls, export lists ([details](#symbols-of-libsystembtbd)) |
| compiler-rt builtins in `libSystem.B.tbd` | LLVM `apple_versioning.c` and `CMakeLists.txt` ([details](#compiler-rt-builtins-in-libsystembtbd)) |
| Functions of libunwind without a header | `libunwind/src/libunwind.cpp` of apple-oss libunwind-201 ([details](#functions-of-libunwind-without-a-header)) |
| Private symbols of libSystem | Private headers of the apple-oss projects dyld, libmalloc, libdispatch, libplatform, libclosure ([details](#private-symbols-of-libsystem)) |
| Other public symbols of `libSystem.B.tbd` without a header | apple-oss Libc, libplatform, Libm, libpthread ([details](#other-symbols-of-libsystembtbd-without-a-header)) |
| `mach_vm_*` in the SDKs of iOS, tvOS, watchOS and visionOS | The private MIG interface of xnu ([details](#mach_vm_-on-ios-tvos-watchos-and-visionos)) |
| libedit's readline layer | The install script of apple-oss libedit ([details](#libedits-readline-layer)) |
| Symbols of the other `.tbd`s | Headers and export lists of the apple-oss projects ([details](#symbols-of-the-other-tbds)) |
| Symbols of `libiconv.2.tbd` | The public headers of apple-oss libiconv ([details](#symbols-of-libiconv2tbd)) |
| `liblzma.5.tbd` | xz 5.0.8 (upstream), libtool, apple-oss libarchive ([details](#liblzma5tbd)) |
| Symbols of libc++ and libc++abi | LLVM's ABI lists ([details](#symbols-of-libc-and-libcabi)) |
| libstdc++ of macOS 10.9 to 10.13 and iOS 4.2 | Apple's open source libstdcxx: headers and export lists ([details](#libstdc-gcc-421)) |
| Startup objects `crt1.10.6.o`, ... | apple-oss Csu, Clang `Darwin.cpp`, ld64 ([details](#startup-objects-csu)) |
| libkeymgr symbols in `libSystem.B.tbd` | apple-oss keymgr: `keymgr.c`, `keymgr.xcodeproj` ([details](#libkeymgr)) |
| libc++ release of each macOS release | LLVM's availability table ([details](#libc-release-of-each-macos-release)) |

**Headers**

| What | Public source |
|---|---|
| Headers of the Open SDK | The install scripts of the apple-oss projects ([details](#headers-of-the-open-sdk)) |
| Repairs of those headers | Own work, with a notice in each file ([details](#repairs-of-those-headers)) |
| `__exp10`, `__sinpi`, `FP_FAST_FMA`, `HUGE`, `fpclassify`, ... in `math.h` | LLVM, Clang, XLA, GDL, apple-oss Libm ([details](#additions-to-mathh)) |
| `TargetConditionals.h` | CarbonHeaders, compiler macros ([details](#targetconditionalsh)) |
| `architecture/arm64/fenv.h` | apple-oss Libm, Arm Architecture Reference Manual, xnu ([details](#architecturearm64fenvh)) |
| `libDER/DERItem.h`, `libDER/libDER_config.h` | xnu `EXTERNAL_HEADERS/libDER/` ([details](#libderderitemh-libderlibder_configh)) |
| `os/log.h` | LLVM, Swift 5.2.5, xnu, configd ([details](#oslogh)) |
| `os/signpost.h`, `os/activity.h`, `os/trace.h` | Swift 5.2.5, apple-oss Security, xnu; some values chosen by the generator ([details](#ossignposth-osactivityh-ostraceh)) |
| `sysdir.h` | apple-oss configd, system_cmds and Libc, programs that call it ([details](#sysdirh)) |
| `xpc/xpc.h` and its symbols | Apple's XPC documentation, WebKit `XPCSPI.h` ([details](#xpcxpch-and-its-symbols)) |
| `stdbool.h`, `stdarg.h`, `float.h` of the scans | ISO C99, Clang's predefined macros ([details](#c-headers-of-the-scans)) |

**Frameworks**

| What | Public source |
|---|---|
| `CoreFoundation.modulemap`, `CFCompat.h.in` | swift-corelibs-foundation, AvailabilityVersions, Clang's documentation ([details](#corefoundationmodulemap-cfcompathin)) |
| Newer `CoreFoundation` declarations and symbols | swift-corelibs-foundation, Apple's documentation ([details](#newer-corefoundation-declarations-and-symbols)) |
| `CoreServices/FSEvents.h` and its symbols | Apple's documentation, fsevent-sys, dotnet/macios ([details](#coreservicesfseventsh-and-its-symbols)) |
| Headers of `CoreGraphics` (geometry, affine transforms) | Apple's documentation, swift-corelibs-foundation, Swift, GNUstep ([details](#the-headers-of-coregraphics)) |
| `Security` names of macOS 27.0 | Apple's documentation, apple-oss Security 61901.120.67 ([details](#security-names-of-macos-270)) |
| `IOKit` device families | IOKitUser's module map, the Xcode projects of the families, IOUSBFamily 560.4.2, IOSerialFamily 93.200.2, Apple documentation ([details](#iokit-device-families)) |
| Link stubs of 27 frameworks (Foundation, AppKit, CoreGraphics, ...), almost all without headers in the Open SDK | Apple's documentation, GNUstep, open projects ([details](#link-stubs-from-apples-documentation)) |
| `OpenGL.framework` (headers, link stub) | Khronos OpenGL Registry (`gl.xml`), open projects that declare CGL ([details](#openglframework)) |
| Install names of Foundation, CoreServices | dyld and the apple-oss projects CF and Security ([details](#install-names-of-foundation-coreservices)) |
| Layout of the frameworks, `Cocoa.framework` | Apple's documentation of framework bundles and of Cocoa, python-build-standalone ([details](#framework-layout-and-cocoaframework)) |
| Swift runtime stubs | The swift.org package ([details](#swift-runtime-stubs)) |

**SDK metadata and releases**

| What | Public source |
|---|---|
| `SDKSettings.json`, `SDKSettings.plist` | The keys that Clang and OSXCross read ([details](#sdksettingsjson-sdksettingsplist)) |
| SDKs of iOS (experimental) | xnu, Clang, AvailabilityVersions ([details](#iphoneos-and-iphonesimulator-sdks-experimental)) |
| SDKs of watchOS and xrOS (experimental) | xnu, apple-oss Libc, Clang, LLVM ([details](#watchos-watchsimulator-xros-and-xrsimulator-sdks-experimental)) |
| SDK of iOS 10.3, `armv7k` | LLVM, apple-oss Csu, objc4, libunwind ([details](#iphoneos-103-sdk-armv7-armv7s-arm64-and-armv7k)) |
| SDK of iOS 4.2 (`armv6`, `armv7`) | Clang, GCC, LLVM ([details](#iphoneos-42-sdk-armv6-and-armv7)) |
| SDKs of tvOS (experimental) | xnu, apple-oss Libc, Clang ([details](#appletvos-and-appletvsimulator-sdks-experimental)) |
| `SystemVersion.plist`, the releases | AppleDB for the build number of each release ([details](#systemversionplist-the-releases)) |
| `availability-extra.dsl` | AvailabilityVersions, release notes, LLVM ([details](#availability-extradsl)) |
| Manifests | distribution-macOS, `git ls-remote` ([details](#manifests)) |

## Details of the sources

### Install names and versions of the `.tbd`s

**Files:**

- `data/libraries.txt`
- `data/library-versions.txt`

**Details:**

Every `.tbd` gives the install name of its library (the path at which a program looks for it at run time,  
`/usr/lib/libSystem.B.dylib`, for example) and its current and compatibility version.  
`data/libraries.txt` has one line per library with these values and, in its last column, the file that states them.  
An older release whose project sets other versions has a line in `data/library-versions.txt` with them and their file:
- `libz.1` is 1.2.11 in the `zlib/zlib.xcconfig` of macOS 10.14 to 13.3  
  (`zlib-76` of 10.14 and 11.3, `zlib-70.200.4` of 10.15, `zlib-77` of 12.3, `zlib-83` of 13.3).
- `libbz2.1.0` is 1.0.5 in the `bzip2/xcodeconfig/libs.xcconfig` of macOS 10.14 to 11.3  
  (`bzip2-44` of 10.14 and 11.3, `bzip2-38.200.3` of 10.15).

**Sources** (one per library, named in its line; for every release the file of the tag of its manifest):

- the xcconfig files, Xcode projects and Makefiles of the apple-oss projects  
  (`Libsystem/Libsystem.xcconfig`, `libiconv/libiconv.xcodeproj`, `libpcap/Makefile`, ...)
- LLVM's install-property tests and `CMakeLists.txt` (libc++, libc++abi)
- dyld's source (Foundation)

**Chosen by the generator:**

- the lowest possible value (`1.0.0` for the frameworks whose versions no open source gives);  
  the sections below do not repeat this.
- a current version that is the number of a tag (`tag:<project>`) whose second or third component is above 255  
  (`Security-58286.270.3.0.1`, `configd-963.270.3` of macOS 10.14): only the components before it (58286, 963).  
  The version of a Mach-O library is X.Y.Z with Y and Z up to 255, and no open source says what Apple's build made of these tags.
- libffi of macOS 10.14 ([libffi-18.1](https://github.com/apple-oss-distributions/libffi/tree/libffi-18.1)) sets no version in `libffi.xcodeproj`:  
  the current version is its tag, as for libresolv, and the compatibility version the default 1.

**Checks:** `tools/check_libraries.py --macos RELEASE SRC` checks both tables against the clones of a release: every install name and version that a project file of the clones gives. It lists the values it cannot check there (the frameworks, the current versions of the form `tag:`) as "not checked".

---

### Symbols of `libSystem.B.tbd`

**Files:**

- `helpers/libsystem_syms.py`
- `helpers/syscall_syms.py`
- `data/symbols/libsystem-*.txt`

**Sources:**

- apple-oss [Libc](https://github.com/apple-oss-distributions/Libc/tree/Libc-1752.120.2), [Libm](https://github.com/apple-oss-distributions/Libm/tree/Libm-2026), [libpthread](https://github.com/apple-oss-distributions/libpthread/tree/libpthread-539.100.4), [libplatform](https://github.com/apple-oss-distributions/libplatform/tree/libplatform-375.120.2), [libmalloc](https://github.com/apple-oss-distributions/libmalloc/tree/libmalloc-812.100.31), [libdispatch](https://github.com/apple-oss-distributions/libdispatch/tree/libdispatch-1542.100.32), [Libinfo](https://github.com/apple-oss-distributions/Libinfo/tree/Libinfo-600), [libresolv](https://github.com/apple-oss-distributions/libresolv/tree/libresolv-96), [Libnotify](https://github.com/apple-oss-distributions/Libnotify/tree/Libnotify-348.120.4),  
  [copyfile](https://github.com/apple-oss-distributions/copyfile/tree/copyfile-240), [removefile](https://github.com/apple-oss-distributions/removefile/tree/removefile-85.100.6), [dyld](https://github.com/apple-oss-distributions/dyld/tree/dyld-1378), [libunwind](https://github.com/apple-oss-distributions/libunwind/tree/libunwind-201), [syslog](https://github.com/apple-oss-distributions/syslog/tree/syslog-406), [libclosure](https://github.com/apple-oss-distributions/libclosure/tree/libclosure-96), [architecture](https://github.com/apple-oss-distributions/architecture/tree/architecture-282): headers, source code, alias lists
- apple-oss [cctools](https://github.com/apple-oss-distributions/cctools/tree/cctools-1024.3): [`libmacho`](https://github.com/apple-oss-distributions/cctools/tree/cctools-1024.3/libmacho)
- [xnu](https://github.com/apple-oss-distributions/xnu/tree/xnu-12377.121.6): [`libsyscall`](https://github.com/apple-oss-distributions/xnu/tree/xnu-12377.121.6/libsyscall) ([`syscall.map`](https://github.com/apple-oss-distributions/xnu/blob/xnu-12377.121.6/libsyscall/Platforms/syscall.map), [`create-syscalls.pl`](https://github.com/apple-oss-distributions/xnu/blob/xnu-12377.121.6/libsyscall/xcodescripts/create-syscalls.pl)), [`osfmk/mach`](https://github.com/apple-oss-distributions/xnu/tree/xnu-12377.121.6/osfmk/mach), [`libkern/os`](https://github.com/apple-oss-distributions/xnu/tree/xnu-12377.121.6/libkern/os), [`libkern/libkern/OSAtomic.h`](https://github.com/apple-oss-distributions/xnu/blob/xnu-12377.121.6/libkern/libkern/OSAtomic.h)
- apple-oss [CommonCrypto](https://github.com/apple-oss-distributions/CommonCrypto/tree/CommonCrypto-600035), [launchd](https://github.com/apple-oss-distributions/launchd/tree/launchd-842.92.1): public headers, [`exports.exp-in`](https://github.com/apple-oss-distributions/CommonCrypto/blob/CommonCrypto-600035/exports.exp-in), [`liblaunch/*.c`](https://github.com/apple-oss-distributions/launchd/tree/launchd-842.92.1/liblaunch), [`liblaunch/bootstrap_priv.h`](https://github.com/apple-oss-distributions/launchd/blob/launchd-842.92.1/liblaunch/bootstrap_priv.h)
- [Libsystem](https://github.com/apple-oss-distributions/Libsystem/tree/Libsystem-1356): [`requiredlibs`](https://github.com/apple-oss-distributions/Libsystem/blob/Libsystem-1356/requiredlibs), source code
- [LLVM](https://github.com/llvm/llvm-project/tree/llvmorg-23.1.6) 23.1.6: [`llvm/include/llvm/IR/RuntimeLibcalls.td`](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.6/llvm/include/llvm/IR/RuntimeLibcalls.td), [`llvm/include/llvm/IR/RuntimeLibcalls.h`](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.6/llvm/include/llvm/IR/RuntimeLibcalls.h), [`llvm/lib/Analysis/TargetLibraryInfo.cpp`](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.6/llvm/lib/Analysis/TargetLibraryInfo.cpp)
- [Swift](https://github.com/swiftlang/swift/tree/swift-5.2.5-RELEASE) 5.2.5: [`stdlib/public/Darwin/os/os.m`](https://github.com/swiftlang/swift/blob/swift-5.2.5-RELEASE/stdlib/public/Darwin/os/os.m)

**Details:**

`libSystem.B.tbd` lists the functions and variables that a program can link from libSystem  
(`printf`, `pthread_create`, ...). The list starts with the headers of the Open SDK and is then narrowed down:

- Every function and global variable that a header declares is a candidate (`printf` from `stdio.h`),  
  under the name that the header gives the linker (on x86_64, `stat` is `_stat$INODE64`).  
  The headers are those that the Open SDK installs from the apple-oss projects ([Headers of the Open SDK](#headers-of-the-open-sdk)).
- A header can also declare what libSystem does not define (a function of another library or of the kernel).  
  So a candidate is kept only if the source code of a project that libSystem is built from names it  
  (the projects and xnu directories above: `USERLAND` in `helpers/libsystem_syms.py`).

A declaration alone is not enough:

- The name must also occur in the sources outside of the public headers. `gtty`, for example, is only declared.  
  Two exceptions:
  - `mach/syscall_sw.h` counts as a source: `libsyscall/mach/mach_traps.s` of xnu includes it to make the system call stubs  
    of Mach.
  - ctype, wctype and byte order functions, inline in the headers, are kept by their name: `locale/isctype.c` and  
    `locale/iswctype.c` of apple-oss Libc ask the headers for extern versions of the inline functions, and `net/byteorder.3`  
    names `htonl`, `htons`, `ntohl` and `ntohs`. The pattern of names (`HELPER` in `helpers/libsystem_syms.py`) is a heuristic  
    chosen by the generator: not every name that matches has a definition that these sources show.
- On iOS, tvOS, watchOS and visionOS, names are left out that the headers make unavailable on that platform and on iOS  
  (`NSAddImage`, `wordexp`). What only tvOS or watchOS prohibits (`fork`) stays (chosen by the generator: the header shows  
  the prohibition, not what libSystem exports there).
- The `__register_frame_info`, `__register_frame_table` and `__deregister_frame_info` functions of GCC are only in  
  the macOS SDKs up to 12.3, for `i386` and `x86_64` (the limit 12.3 is chosen). The macro `NEVER_HERE` of  
  `Unwind_AppleExtras.cpp` names them: despite its name it hides them only for the targets macOS 10.4 to 10.6,  
  and it is empty for ARM. They are left out for `arm64`, later releases of macOS and the other platforms (chosen).

Then names are added that the headers do not give:

- Second names under which a library exports a function (aliases): the alias lists of Libc (`xcodescripts/alias.list`),  
  libpthread (`xcodescripts/pthread.aliases`), libplatform (`xcodeconfig/libplatform.aliases`) and libdispatch  
  (`xcodeconfig/libdispatch.aliases`), and the maps of system call names of xnu (`libsyscall/Platforms/syscall.map`,  
  also per architecture). The second name of a line (`___stat64`) only counts if `create-syscalls.pl` makes a stub  
  of that name for the architecture.
- The raw system call stubs (`___open`, `___ulock_wait`, ...): what xnu's  
  `libsyscall/xcodescripts/create-syscalls.pl` makes (`helpers/syscall_syms.py`). Where a map line takes over the plain  
  name (`_close` is `___close_nocancel` on `i386`, `_stat` is `___stat64` on `arm64`), the script makes the stub of that  
  architecture as `___close` (`___stat`).
- The math functions of x86_64 that `math.h` does not declare: the export list of Libm for Intel (`Exports/libm_Intel.a.exp`).  
  That is the list of macOS. No source has one for the simulators: they only get the names that the ARM `math.h` declares too (a choice).
- The functions of CommonCrypto (`CC_SHA256`, ...): libSystem re-exports libcommonCrypto (`Libsystem/requiredlibs`);  
  the public headers of CommonCrypto, as far as its `exports.exp-in` exports them.
- The functions of launchd (`launch_data_alloc`, ...): libSystem re-exports libxpc, which contains them (`Libsystem/requiredlibs`);  
  the public headers of launchd, as far as its `liblaunch/*.c` defines them,  
  and `_bootstrap_get_root` and `_bootstrap_look_up_per_user` of its `bootstrap_priv.h`.
- On x86_64 also the old plain names (`_opendir` next to `_opendir$INODE64`), which configure scripts look for:
  Libc builds a "legacy" variant of these functions (`VARIANT_LEGACY_MACROS` in `xcodescripts/variants.xcconfig`).
- On i386 (macOS 10.9 to 10.13) the names that the headers give with POSIX 2003 behaviour (`_close$UNIX2003`, `_opendir$INODE64$UNIX2003`):
  the scan reads the headers of the Open SDK for i386 in every mode, also with `_DARWIN_NO_64_BIT_INODE` (32-bit inode numbers  
  with `$UNIX2003`: `_opendir$UNIX2003`; `sys/cdefs.h` of xnu defines the macro) and the legacy mode.  
  The names with `$NOCANCEL$UNIX2003` of functions that Libc builds in a variant of their own (`_usleep`, `_waitpid`, ...)  
  are not in the list, as the `$NOCANCEL` names of those functions are missing for every architecture.
- On i386 and x86_64 also `_i386_get_ldt` and `_i386_set_ldt` of `<i386/user_ldt.h>`: the i386 and the x86_64 part of xnu's  
  `libsyscall/custom/custom.s` define them as globals (`.globl _i386_get_ldt`); the scan of the headers skips the directory `i386`.
- Single names added or taken out by hand, each with the file that defines it (`data/symbols/libsystem-extra.txt`,  
  `libsystem-exclude.txt`).
  - The libcalls, the functions that the compiler calls instead of `exp10`, `pow(10, x)`, and `sin` and `cos` of the same value:  
    `__exp10` and `__exp10f` (every architecture) and `__sincos_stret` and `__sincosf_stret` (64-bit architectures).  
    LLVM's `RuntimeLibcalls.td` (`DarwinExp10`, `DarwinSinCosStret`), `RuntimeLibcalls.h` (`darwinHasSinCosStret`: macOS 10.9 and  
    later, not i386) and `TargetLibraryInfo.cpp` (`exp10` is `__exp10` on macOS 10.9 and later) name them for macOS 10.9 and later.
  - `__sinpi`, `__cospi`, `__tanpi`, `__sincospi`, `__sincospi_stret` and their `float` variants (64-bit architectures).  
    LLVM's [`llvm/lib/Analysis/TargetLibraryInfo.cpp`](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.6/llvm/lib/Analysis/TargetLibraryInfo.cpp) (`hasSinCosPiStret`) says that macOS has  
    `__sinpi`, `__cospi` and `__sincospi_stret` from 10.9 on, not on i386; `SimplifyLibCalls.cpp` calls `__sincospi_stret` instead of  
    `__sinpi` and `__cospi` of the same value. `RuntimeLibcalls.td` (`DarwinSinCosStret`) has `__sincospi` under the same condition  
    (LLVM notes there that the release is a guess), and LLVM calls it for macOS 10.9 (`llvm.sincospi.ll`).  
    `__tanpi` is in Clang's `Builtins.td`. No source names its first release or its architectures, so it gets those of `__sinpi`  
    (chosen by the generator). Clang has it since January 2014  
    ([8799445](https://github.com/llvm/llvm-project/commit/87994450657e)), when macOS 10.9 was the current release, and Apple's  
    [clang-503.0.38](https://github.com/apple-oss-distributions/clang/blob/clang-503.0.38/src/tools/clang/include/clang/Basic/Builtins.def) has it too.
  - `__pthread_mutex_enable_legacy_mode` (macOS 10.11 and later, only macOS): `pthread/pthread_spis.h` of apple-oss  
    libpthread declares it and no other source names it. `dlsym` finds it on macOS 27.3.1 (`arm64`, `x86_64`).
  - `__os_log_impl` and `_os_log_type_enabled`, which the macros of `os/log.h` call ([below](#oslogh)).
  - `_sysdir_start_search_path_enumeration` and `_sysdir_get_next_search_path_enumeration` of `sysdir.h` ([below](#sysdirh)).  
  The files that the list names are those of macOS 11 and later, so a release before it (macOS 10.9 to 10.15) gets a name of  
  `libsystem-extra.txt` only if a source of that release (a project of its manifest) mentions it, or another source says that  
  it is there; the list names the releases whose sources do not (the third column): `__availability_version_check`,  
  `___chkstk_darwin` and the `_bootstrap_*` names are not in any of them, `__os_log_default` and `_os_log_create` not in those  
  of 10.9 to 10.11, `__os_log_impl` and `_os_log_type_enabled` not in those of 10.9 to 10.13. The `_sysdir_*` names are there  
  from macOS 10.12 on.  
  Some of the sources name a function without its architecture or library. Every name of the list for macOS 26.5 is there for  
  `arm64` and `x86_64` (checked on macOS 27.3), except `dyld_stub_binder`, which `dlsym` cannot look up.

More symbols, each in a section of its own:
- The builtins of compiler-rt: [below](#compiler-rt-builtins-in-libsystembtbd).
- The functions of libunwind that no header declares: [below](#functions-of-libunwind-without-a-header).
- The private symbols that the sanitizers of compiler-rt need, and those of the blocks runtime: [below](#private-symbols-of-libsystem).
- Public functions that the scan of the headers does not find: [below](#other-symbols-of-libsystembtbd-without-a-header).
- The symbols of libxpc (full Open SDK): [below](#xpcxpch-and-its-symbols).

**Chosen by the generator:**

- macOS 12.3 as the last release whose SDK has the names of `NEVER_HERE` (`__register_frame_info`, ...), and that  
  they are left out for `arm64`, later releases and the other platforms;
- the pattern of the ctype, wctype and byte order functions;
- that what only tvOS or watchOS prohibits stays in the list.

**Checks:** `dlsym` finds `__pthread_mutex_enable_legacy_mode` on macOS 27.3.1 (`arm64`, `x86_64`).

---

### compiler-rt builtins in `libSystem.B.tbd`

**Files:**

- `data/symbols/compiler-rt.txt`
- `lib/stubs.sh`

**Sources:**

- [LLVM](https://github.com/llvm/llvm-project/tree/llvmorg-23.1.6) 23.1.6: [`compiler-rt/lib/builtins/apple_versioning.c`](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.6/compiler-rt/lib/builtins/apple_versioning.c) (the same file in LLVM 16 to 23),  
  [`compiler-rt/lib/builtins/CMakeLists.txt`](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.6/compiler-rt/lib/builtins/CMakeLists.txt), [`int_types.h`](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.6/compiler-rt/lib/builtins/int_types.h), [`Darwin-excludes/osx.txt`](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.6/compiler-rt/lib/builtins/Darwin-excludes/osx.txt),  
  [`Darwin-excludes/ios7-arm64.txt`](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.6/compiler-rt/lib/builtins/Darwin-excludes/ios7-arm64.txt), [`Darwin-excludes/README.TXT`](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.6/compiler-rt/lib/builtins/Darwin-excludes/README.TXT)
- LLVM issue [105997](https://github.com/llvm/llvm-project/issues/105997): `__divdc3` is undefined on arm64
- [Libsystem](https://github.com/apple-oss-distributions/Libsystem/tree/Libsystem-1356): [`requiredlibs`](https://github.com/apple-oss-distributions/Libsystem/blob/Libsystem-1356/requiredlibs)

**Details:**

The builtins are helper functions that code made by Clang calls for what the CPU has no instruction for  
(`__divti3` for a 128-bit division, `__muldc3` for a complex multiplication, `__atomic_*` for objects that are not lock-free).  
libSystem contains them: `Libsystem/requiredlibs` of the open source release names `compiler_rt`.
- Which builtins libSystem has: `apple_versioning.c`,  
  `NOT_HERE_BEFORE_10_6` ("Symbols in libSystem.dylib in 10.6 and later") and  
  `NOT_HERE_IN_10_8_AND_EARLIER` (the `__atomic_*` functions).  Not taken over are the sections  
  `#if __powerpc__` and `#if __arm__ && __DYNAMIC__`.  That leaves 99 + 40 names.
- Which of them each architecture has: what compiler-rt builds for it (`CMakeLists.txt`):  
  132 names for x86_64, 60 for arm64, 98 for i386 (macOS 10.9 to 10.13).  The file has the architectures per name  
  (`all`, or a list such as `x86_64,arm64`).
  - arm64: `apple_versioning.c` does not say for which architectures a name holds. `ios7-arm64.txt` lists 16 builtins that  
    compiler-rt leaves out for arm64. `README.TXT` gives two reasons for such a list (not supported on Darwin, or contained in  
    the OS), not which one holds for a name. arm64 gets these 16 and the 40 `__atomic_*` functions (chosen).  
    `__muldc3`, `__mulsc3`, `__fixunssfti` and `__clear_cache` are not in that list, but `apple_versioning.c` has them, and they  
    are there for `arm64` (checked on macOS 27.3). Without `__muldc3` and `__mulsc3`, C code that multiplies complex numbers  
    would need compiler-rt.  
    C code that divides complex numbers for arm64 needs compiler-rt (`__divdc3`, `__divsc3`).
  - `__clear_cache` and `__enable_execute_stack` are only in the SDKs for macOS (`data/symbols/macos-only.txt`): the simulators  
    of iOS, tvOS and watchOS 26.5 have no `__clear_cache` (`arm64`, `x86_64`) and no `__enable_execute_stack` (`x86_64`),  
    checked on macOS 27.3. For the devices and visionOS this is chosen.
  - The 128-bit integer builtins (30 names with `ti`: `__divti3`, `__fixdfti`, ...) are only built for the 64-bit architectures:
    their sources are empty unless `CRT_HAS_128BIT` is defined, which `int_types.h` does under `__SIZEOF_INT128__`;  
    i386 has no `__int128`.
  - The x87 variants (12 names: `x86_80_BIT_SOURCES`) are built for x86_64 and i386 (`i386_SOURCES` contains them too);  
    the four with 128-bit integers (`__fixxfti`, `__fixunsxfti`, `__floattixf`, `__floatuntixf`) only for x86_64.
  - `__enable_execute_stack` is only built for x86_64 and i386: LLVM 23 has `list(REMOVE_ITEM aarch64_SOURCES enable_execute_stack.c)`  
    "Don't build enable_execute_stack on arm64 darwin" for Apple platforms (not yet in LLVM 21).

**Not in the Open SDK:** the tf variants (7 names), for both architectures: they need a 128-bit floating-point type (`CRT_HAS_TF_MODE`  
in `int_types.h`); `long double` is the x87 type on x86_64 and `double` on arm64, and Clang has no `__float128` for these targets  
(tested with Clang 23). `Darwin-excludes/osx.txt` also lists five tf builtins.

**Chosen by the generator:**

- that libSystem has for `arm64` the 16 builtins of `ios7-arm64.txt` and the 40 `__atomic_*` functions.

**Checks:** a check of the result, not a source of names: `libclang_rt.osx.a` of an open source build of LLVM 23.1.6  
defines the 92 (x86_64) and 79 (arm64) names of the first section (for arm64 more than the list takes) and none of the  
tf variants.

---

### Functions of libunwind without a header

**Files:**

- `data/symbols/libunwind.txt`
- `lib/stubs.sh`

**Sources:**

- apple-oss [libunwind](https://github.com/apple-oss-distributions/libunwind/tree/libunwind-201), tag `libunwind-201` (manifest): [`libunwind/src/`](https://github.com/apple-oss-distributions/libunwind/tree/libunwind-201/libunwind/src)
- [dyld](https://github.com/apple-oss-distributions/dyld/tree/dyld-1378): [`include/mach-o/dyld_priv.h`](https://github.com/apple-oss-distributions/dyld/blob/dyld-1378/include/mach-o/dyld_priv.h), [`libdyld/libdyldGlue.cpp`](https://github.com/apple-oss-distributions/dyld/blob/dyld-1378/libdyld/libdyldGlue.cpp)
- [LLVM](https://github.com/llvm/llvm-project): [`libunwind/src/libunwind.cpp`](https://github.com/llvm/llvm-project/blob/llvmorg-17.0.0/libunwind/src/libunwind.cpp) of [`llvmorg-17.0.0`](https://github.com/llvm/llvm-project/tree/llvmorg-17.0.0) (compared); [`llvm/lib/ExecutionEngine/RuntimeDyld/RTDyldMemoryManager.cpp`](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.6/llvm/lib/ExecutionEngine/RuntimeDyld/RTDyldMemoryManager.cpp)  
  and [`llvm/lib/ExecutionEngine/Orc/TargetProcess/RegisterEHFrames.cpp`](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.6/llvm/lib/ExecutionEngine/Orc/TargetProcess/RegisterEHFrames.cpp) of [`llvmorg-23.1.6`](https://github.com/llvm/llvm-project/tree/llvmorg-23.1.6) (they call `__register_frame`)

**Details:**

Functions that libunwind (part of libSystem) exports but that no installed header declares;  
LLVM's JIT (RTDyldMemoryManager, ORC) uses them to register the unwind information of the code it makes.
- `libunwind/src/libunwind.cpp` defines `__unw_add_dynamic_fde` and  
  `__unw_remove_dynamic_fde` without `_LIBUNWIND_HIDDEN`.
  - `libunwind/src/CMakeLists.txt` compiles with `-fvisibility=hidden` only the objects of the static library  
    (`unwind_static_objects`), so the dynamic library exports them.
  - They are declared in `libunwind/src/libunwind_ext.h`, which is not installed.
  - `UnwindLevel1-gcc-ext.c` (`__register_frame`, `__deregister_frame`) calls them.
- `_unw_iterate_dwarf_unwind_cache`: `_LIBUNWIND_WEAK_ALIAS(__unw_iterate_dwarf_unwind_cache, unw_iterate_dwarf_unwind_cache)`  
  exports the alias (`_LIBUNWIND_EXPORT` in `libunwind/src/config.h`); the function itself is hidden.
- The other `__unw_*` functions are `_LIBUNWIND_HIDDEN`; their aliases `unw_*` are in `libunwind.h`.
- macOS 10.9 to 10.15 (apple-oss [libunwind-35.3](https://github.com/apple-oss-distributions/libunwind/tree/libunwind-35.3) and `libunwind-35.4`, `src/libuwind.cxx`):
  `unw_iterate_dwarf_unwind_cache` is `EXPORT`, `_unw_add_dynamic_fde` and `_unw_remove_dynamic_fde` have no `EXPORT`,  
  so only the first is in the list for that release (`!10.9,...,!10.15` on the other two lines).
- `_dyld_find_unwind_sections`, which libunwind calls (`libunwind/src/AddressSpace.hpp`, under `__APPLE__`),  
  is in `data/symbols/libsystem-spi.txt`: dyld's `dyld_priv.h` declares it, `libdyldGlue.cpp` defines it.

**Not in the Open SDK:** LLVM's libunwind (`llvmorg-17.0.0` and later) has the same names and four more exports  
(`__unw_add_dynamic_eh_frame_section`, `__unw_add_find_dynamic_unwind_sections` and their `remove` functions).  
Nothing open shows that macOS has them.

---

### Private symbols of libSystem

**Files:**

- `data/symbols/libsystem-spi.txt`
- `helpers/spi_syms.py`
- `lib/stubs.sh`
- `data/symbols/ios-introduced.txt`
- `tests/platform-check.sh`
- `tests/run.sh`
- `tests/programs/recursive_lock.c`

**Sources:**

- [dyld](https://github.com/apple-oss-distributions/dyld/tree/dyld-1378): [`include/mach-o/dyld_priv.h`](https://github.com/apple-oss-distributions/dyld/blob/dyld-1378/include/mach-o/dyld_priv.h), [`libdyld/libdyldGlue.cpp`](https://github.com/apple-oss-distributions/dyld/blob/dyld-1378/libdyld/libdyldGlue.cpp)
- apple-oss [libmalloc](https://github.com/apple-oss-distributions/libmalloc/tree/libmalloc-812.100.31), [libdispatch](https://github.com/apple-oss-distributions/libdispatch/tree/libdispatch-1542.100.32): their private headers (below) and source files
- apple-oss [libplatform](https://github.com/apple-oss-distributions/libplatform/tree/libplatform-375.120.2): its source files,  
  [`private/os/lock_private.h`](https://github.com/apple-oss-distributions/libplatform/blob/libplatform-375.120.2/private/os/lock_private.h#L386-L463),  
  [`src/os/lock.c`](https://github.com/apple-oss-distributions/libplatform/blob/libplatform-375.120.2/src/os/lock.c#L837-L916),  
  [`xcodeconfig/libplatform.xcconfig`](https://github.com/apple-oss-distributions/libplatform/blob/libplatform-375.120.2/xcodeconfig/libplatform.xcconfig#L7),  
  `lock_private.h` of [`libplatform-177.270.1`](https://github.com/apple-oss-distributions/libplatform/blob/libplatform-177.270.1/private/os/lock_private.h#L381-L458) (macOS 10.14),  
  `lock_private.h` of [`libplatform-161.50.1`](https://github.com/apple-oss-distributions/libplatform/blob/libplatform-161.50.1/private/os/lock_private.h) (macOS 10.13)
- [LLVM](https://github.com/llvm/llvm-project/tree/llvmorg-23.1.6) 23.1.6: [`compiler-rt/lib/`](https://github.com/llvm/llvm-project/tree/llvmorg-23.1.6/compiler-rt/lib) (which symbols the sanitizers use),  
  and of main at commit [b795a36fa716](https://github.com/llvm/llvm-project/commit/b795a36fa716307e023b75343d214669b9f162ee) (LLVM 24): [`compiler-rt/lib/tsan/rtl/tsan_interceptors_mac.cpp`](https://github.com/llvm/llvm-project/blob/b795a36fa716307e023b75343d214669b9f162ee/compiler-rt/lib/tsan/rtl/tsan_interceptors_mac.cpp#L413-L444),  
  and of `llvmorg-23.1.8`: [`tsan_interceptors_mac.cpp`](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.8/compiler-rt/lib/tsan/rtl/tsan_interceptors_mac.cpp)
- apple-oss [libclosure](https://github.com/apple-oss-distributions/libclosure/tree/libclosure-96): [`Block_private.h`](https://github.com/apple-oss-distributions/libclosure/blob/libclosure-96/Block_private.h), [`Blocks.alias`](https://github.com/apple-oss-distributions/libclosure/blob/libclosure-96/Blocks.alias), [`data.c`](https://github.com/apple-oss-distributions/libclosure/blob/libclosure-96/data.c), [`runtime.cpp`](https://github.com/apple-oss-distributions/libclosure/blob/libclosure-96/runtime.cpp)

**Details:**

The sanitizers of compiler-rt (AddressSanitizer, ThreadSanitizer, ...) declare and call private functions and variables  
of libSystem that no public header declares; the list names the user of each.  
The Open SDK gets only the symbols in `libSystem.B.tbd`, no private header.  
Each symbol is declared in a private header of its project and defined in its source:
- dyld `dyld_priv.h` (`_dyld_get_shared_cache_uuid`, `_dyld_get_shared_cache_range`, `_dyld_get_image_slide`, `_dyld_find_unwind_sections`,  
  `dyld_shared_cache_iterate_text`, `_dyld_get_dyld_header`; defined in `libdyldGlue.cpp`)
- libmalloc `private/make_tapi_happy.h` (`malloc_zones`, `malloc_num_zones`)
- libdispatch `private/mach_private.h` (`dispatch_mach_create`, `dispatch_mach_create_f`)  
  and `private/layout_private.h` (`dispatch_queue_offsets`)
- libplatform `private/os/lock_private.h` (`os_unfair_lock_lock_with_options`, `os_lock_lock`, `os_lock_unlock`, `os_lock_trylock`,  
  and from macOS 10.14 `os_unfair_recursive_lock_lock_with_options`, `os_unfair_recursive_lock_trylock`,  
  `os_unfair_recursive_lock_unlock`; defined in `src/os/lock.c`)

The three `os_unfair_recursive_lock_*` names are a lock that its owner may take again.  
ThreadSanitizer of LLVM main (24) intercepts them; that of LLVM 23 (`llvmorg-23.1.8`, `tsan_interceptors_mac.cpp`) does not.  
`OS_UNFAIR_RECURSIVE_LOCK_AVAILABILITY` of `lock_private.h` (libplatform-375.120.2) says macOS 10.14, iOS 12.0, tvOS 12.0  
and watchOS 5.0, so the SDKs of iOS 4.2 and 10.3 do not have them.  
Neither this macro nor `SUPPORTED_PLATFORMS` of `libplatform.xcconfig` names visionOS or its simulator  
(iOS, tvOS, watchOS and their simulators are in `SUPPORTED_PLATFORMS`).

The private symbols of the blocks runtime are 13 names that `Block_private.h` of libclosure declares in every release of  
the Open SDK (macOS 10.9 to 26.5; the manifests name the tag of each release, from libclosure-63 to libclosure-96),  
for programs that declare them themselves:
- `_NSConcreteMallocBlock` (WebKit declares and uses it in [`wtf/BlockPtr.h`](https://github.com/WebKit/WebKit/blob/4940531db2fa/Source/WTF/wtf/BlockPtr.h)), `_NSConcreteAutoBlock`, `_NSConcreteFinalizingBlock`  
  and `_NSConcreteWeakBlockVariable`: defined in `data.c` up to macOS 10.15; since macOS 11 `Blocks.alias` makes them  
  aliases of Objective-C classes, and `data.c` is only for a build without Objective-C.
- `_Block_use_RR2` (libdispatch calls it in `src/object.m`), `Block_size`, `_Block_signature`, `_Block_has_signature`,  
  `_Block_layout`, `_Block_extended_layout`, `_Block_use_stret`, `_Block_tryRetain` and `_Block_isDeallocating`:  
  defined in `runtime.cpp` (`runtime.c` up to macOS 10.13).
- Not in the list: `_Block_copy_collectable`, `_Block_dump`, `_Block_use_GC`, `_Block_use_GC5` and `_Block_use_RR`,  
  which only the header of macOS 10.9 to 10.11 (libclosure-63 and libclosure-65) declares.

The list names the first release of each symbol: the first release whose header (the tag of its manifest) declares it.  
`_dyld_get_dyld_header` is only in the sources of macOS 26.5, so the other releases do not get it (compiler-rt imports it weakly).

**Chosen by the generator:**

- visionOS and its simulator get the three `os_unfair_recursive_lock_*` names as iOS does.

**Checks:** `helpers/spi_syms.py` checks this for each release: from the first release on, the header must declare the name  
and a source file of the project (not a test) must name it; the header of an earlier release must not declare it.

---

### Other symbols of `libSystem.B.tbd` without a header

**Files:**

- `data/symbols/libsystem-extra.txt`
- `lib/stubs.sh`

**Sources:**

- apple-oss [Libc](https://github.com/apple-oss-distributions/Libc/tree/Libc-1752.120.2), [libplatform](https://github.com/apple-oss-distributions/libplatform/tree/libplatform-375.120.2), [Libm](https://github.com/apple-oss-distributions/Libm/tree/Libm-2026), [libpthread](https://github.com/apple-oss-distributions/libpthread/tree/libpthread-539.100.4)
- [swift-numerics](https://github.com/apple/swift-numerics/tree/eb58826429e1eae3a573a3a7b1a6ee3707b81b5f) eb58826: [`Sources/_NumericsShims/include/_NumericsShims.h`](https://github.com/apple/swift-numerics/blob/eb58826429e1eae3a573a3a7b1a6ee3707b81b5f/Sources/_NumericsShims/include/_NumericsShims.h)
- [LLVM review D40856](https://reviews.llvm.org/D40856)

**Details:**

Public functions that the scan of the headers does not find, because the header declares them only under a condition  
or as a macro; each line of the file names the source.
- `fileno_unlocked`: Libc `stdio/FreeBSD/fileno.c` (the header has only a macro).
- `_os_nospin_lock_lock`: libplatform `src/os/lock.c` (`libkern/OSSpinLockDeprecated.h` declares it only with `OSSPINLOCK_USE_INLINED=1`).
- `lgamma_r` and `lgammaf_r` for arm64: `Libm/Source/ARM/math.h` declares them only with `_REENTRANT`; `Libm/Source/ARM/lgamma.c` and `lgammaf.c` define them;  
  the export list of Libm for Intel has them; swift-numerics declares `lgamma_r` itself and links it.
- `____chkstk_darwin` (four underscores), the stack probe of Darwin that Clang calls (LLVM review D40856):  
  `libpthread/src/pthread_asm.s` defines it with `.globl` for x86_64, i386 and arm64,  
  and `src/exports_internal.h` declares the C function `___chkstk_darwin`, whose Mach-O name has the fourth underscore.

**Checks:** the prebuilt Skia of `skia-safe` references `____chkstk_darwin` (see [TESTED.md](TESTED.md)); that is a test result, not a source.

---

### `mach_vm_*` on iOS, tvOS, watchOS and visionOS

**Files:**

- `lib/stubs.sh` (`stubs_mach_vm`)
- `data/symbols/ios-introduced.txt`
- `tests/platform-check.sh`
- `tests/programs/ios_mach_vm.c`

**Sources:**

- apple-oss xnu: [`xnu-12377.121.6` `mach_install_mig.sh`](https://github.com/apple-oss-distributions/xnu/blob/xnu-12377.121.6/libsyscall/xcodescripts/mach_install_mig.sh),  
  [`Libsyscall.xcconfig`](https://github.com/apple-oss-distributions/xnu/blob/xnu-12377.121.6/libsyscall/Libsyscall.xcconfig), [`project.pbxproj`](https://github.com/apple-oss-distributions/xnu/blob/xnu-12377.121.6/libsyscall/Libsyscall.xcodeproj/project.pbxproj),  
  [`mach_vm.defs`](https://github.com/apple-oss-distributions/xnu/blob/xnu-12377.121.6/osfmk/mach/mach_vm.defs), [`mach_vm.c`](https://github.com/apple-oss-distributions/xnu/blob/xnu-12377.121.6/libsyscall/mach/mach_vm.c),  
  [`xnu-12377.1.9` `mach_vm.defs`](https://github.com/apple-oss-distributions/xnu/blob/xnu-12377.1.9/osfmk/mach/mach_vm.defs),  
  [`xnu-11417.121.6` `mach_vm.defs`](https://github.com/apple-oss-distributions/xnu/blob/xnu-11417.121.6/osfmk/mach/mach_vm.defs),  
  [`xnu-10002.81.5` `mach_vm.defs`](https://github.com/apple-oss-distributions/xnu/blob/xnu-10002.81.5/osfmk/mach/mach_vm.defs),  
  [`xnu-8796.101.5` `mach_vm.defs`](https://github.com/apple-oss-distributions/xnu/blob/xnu-8796.101.5/osfmk/mach/mach_vm.defs),  
  [`xnu-7195.101.1` `mach_vm.defs`](https://github.com/apple-oss-distributions/xnu/blob/xnu-7195.101.1/osfmk/mach/mach_vm.defs),  
  [`xnu-6153.141.1` `mach_vm.defs`](https://github.com/apple-oss-distributions/xnu/blob/xnu-6153.141.1/osfmk/mach/mach_vm.defs),  
  [`xnu-4570.71.2` `mach_vm.defs`](https://github.com/apple-oss-distributions/xnu/blob/xnu-4570.71.2/osfmk/mach/mach_vm.defs),  
  [`xnu-3789.51.2` `mach_install_mig.sh`](https://github.com/apple-oss-distributions/xnu/blob/xnu-3789.51.2/libsyscall/xcodescripts/mach_install_mig.sh), [`Libsyscall.xcconfig`](https://github.com/apple-oss-distributions/xnu/blob/xnu-3789.51.2/libsyscall/Libsyscall.xcconfig),  
  [`project.pbxproj`](https://github.com/apple-oss-distributions/xnu/blob/xnu-3789.51.2/libsyscall/Libsyscall.xcodeproj/project.pbxproj), [`mach_vm.defs`](https://github.com/apple-oss-distributions/xnu/blob/xnu-3789.51.2/osfmk/mach/mach_vm.defs),  
  [`xnu-1504.9.17` `Makefile.inc`](https://github.com/apple-oss-distributions/xnu/blob/xnu-1504.9.17/libsyscall/mach/Makefile.inc), [`Makefile.xbs`](https://github.com/apple-oss-distributions/xnu/blob/xnu-1504.9.17/libsyscall/Makefile.xbs),  
  [`mach_vm.defs`](https://github.com/apple-oss-distributions/xnu/blob/xnu-1504.9.17/osfmk/mach/mach_vm.defs)
- distribution-macOS: `release.json` of the tags [`macos-10124`](https://github.com/apple-oss-distributions/distribution-macOS/blob/macos-10124/release.json), [`mac-os-x-1065`](https://github.com/apple-oss-distributions/distribution-macOS/blob/mac-os-x-1065/release.json)
- distribution-iOS: `release.json` of the tags [`ios-42`](https://github.com/apple-oss-distributions/distribution-iOS/blob/ios-42/release.json), [`ios-1031`](https://github.com/apple-oss-distributions/distribution-iOS/blob/ios-1031/release.json),  
  [`ios-1032`](https://github.com/apple-oss-distributions/distribution-iOS/blob/ios-1032/release.json), [`ios-1033`](https://github.com/apple-oss-distributions/distribution-iOS/blob/ios-1033/release.json)

**Details:**

The `mach_vm_*` functions (`mach_vm_allocate`, `mach_vm_region_recurse`, ...) manage the virtual memory of a task.  
`mach/mach_vm.h` of these SDKs is xnu's own `#error`, so a program declares the functions itself,  
and `libSystem.B.tbd` must list them for it to link.
- `mach_install_mig.sh` of `xnu-12377.121.6` makes `mach_vm.defs` private on iOS, tvOS, watchOS and their  
  simulators ([lines 92 to 99](https://github.com/apple-oss-distributions/xnu/blob/xnu-12377.121.6/libsyscall/xcodescripts/mach_install_mig.sh#L92-L99)).
- The Libsyscall project builds the MIG routines and their C wrappers for iOS, tvOS and watchOS:  
  `project.pbxproj` has [`mach_vm.defs`](https://github.com/apple-oss-distributions/xnu/blob/xnu-12377.121.6/libsyscall/Libsyscall.xcodeproj/project.pbxproj#L1562) and [`mach_vm.c`](https://github.com/apple-oss-distributions/xnu/blob/xnu-12377.121.6/libsyscall/Libsyscall.xcodeproj/project.pbxproj#L1699) in Sources,  
  and `Libsyscall.xcconfig` names these platforms in [`SUPPORTED_PLATFORMS`](https://github.com/apple-oss-distributions/xnu/blob/xnu-12377.121.6/libsyscall/Libsyscall.xcconfig#L4).
- The generator takes the names from the private `mach/mach_vm.h` that the script makes for Libsyscall itself.  
  The SDK does not get that header. It declares 23 functions in `xnu-12377.1.9` (26.0) and 24 in  
  `xnu-12377.121.6` (26.5), which adds `mach_vm_reallocate`.
- iOS 10.3 has 19 of them, those of `xnu-3789.51.2` (tag `macos-10124` of distribution-macOS).  
  distribution-iOS has no tag for 10.3; its lists for 10.3.1, 10.3.2 and 10.3.3 name no xnu. In that tag  
  `mach_vm.defs` is [private for iOS](https://github.com/apple-oss-distributions/xnu/blob/xnu-3789.51.2/libsyscall/xcodescripts/mach_install_mig.sh#L91-L95), `Libsyscall.xcconfig` [names `iphoneos`](https://github.com/apple-oss-distributions/xnu/blob/xnu-3789.51.2/libsyscall/Libsyscall.xcconfig#L4),  
  and the project builds [`mach_vm.defs`](https://github.com/apple-oss-distributions/xnu/blob/xnu-3789.51.2/libsyscall/Libsyscall.xcodeproj/project.pbxproj#L1296) and [`mach_vm.c`](https://github.com/apple-oss-distributions/xnu/blob/xnu-3789.51.2/libsyscall/Libsyscall.xcodeproj/project.pbxproj#L1409).
- iOS 4.2 has the same 19, those of `xnu-1504.9.17` (tag `mac-os-x-1065` of distribution-macOS);  
  the list of `ios-42` names no xnu. `Makefile.inc` builds `mach_vm.defs` and the file that MIG makes from it,  
  without a condition on the platform ([lines 17 to 39](https://github.com/apple-oss-distributions/xnu/blob/xnu-1504.9.17/libsyscall/mach/Makefile.inc#L17-L39)), and [maps `armv*` to `arm`](https://github.com/apple-oss-distributions/xnu/blob/xnu-1504.9.17/libsyscall/mach/Makefile.inc#L2).  
  `Makefile.xbs` [runs MIG](https://github.com/apple-oss-distributions/xnu/blob/xnu-1504.9.17/libsyscall/Makefile.xbs#L57) and [installs the header](https://github.com/apple-oss-distributions/xnu/blob/xnu-1504.9.17/libsyscall/Makefile.xbs#L108).  
  These build rules do not name iOS.
- The five newer functions are left out of the SDKs of iOS 4.2 and 10.3 (`ios-introduced.txt`). The first tag  
  checked that has the routine in `mach_vm.defs`, and the last one checked that does not:  
  `mach_vm_page_range_query` `xnu-4570.71.2`, `xnu-3789.51.2`;  
  `mach_vm_remap_new` `xnu-7195.101.1`, `xnu-6153.141.1`;  
  `mach_vm_range_create` `xnu-10002.81.5`, `xnu-8796.101.5`;  
  `mach_vm_update_pointers_with_remote_tags` `xnu-11417.121.6`, `xnu-10002.81.5`;  
  `mach_vm_reallocate` `xnu-12377.121.6`, `xnu-12377.1.9`.

**Chosen by the generator:**

- That `libSystem` of the devices exports these interface functions, on every supported device architecture:  
  the Libsyscall sources establish which routines it builds.
- That `libSystem` of the simulators of iOS, tvOS and watchOS has them: `SUPPORTED_PLATFORMS` names no simulator.
- That `libSystem` of visionOS and its simulator has them: `SUPPORTED_PLATFORMS` does not name visionOS, and  
  the generator runs `mach_install_mig.sh` with `iphoneos` or `iphonesimulator` for it.
- That `libSystem` of iOS 10.3 has those of `xnu-3789.51.2`, and that of iOS 4.2 those of `xnu-1504.9.17`.
- The iOS releases of the five newer functions.

---

### libedit's readline layer

**Files:**

- `lib/libs.sh` (`libs_libedit`)

**Source:**

- apple-oss [libedit](https://github.com/apple-oss-distributions/libedit/tree/libedit-65) (the tag of `data/manifests/`, `libedit-65` for macOS 26.5): [`xcodescripts/install_misc.sh`](https://github.com/apple-oss-distributions/libedit/blob/libedit-65/xcodescripts/install_misc.sh), [`libedit.xcconfig`](https://github.com/apple-oss-distributions/libedit/blob/libedit-65/xcodescripts/libedit.xcconfig)

**Details:**

macOS has no GNU readline: `readline/readline.h` and `libreadline.tbd` are libedit under the names of readline.
- `install_misc.sh` says which files there are: `histedit.h`, `editline/readline.h`,  
  `readline/readline.h` and `readline/history.h` as links to it, and `libedit.2`, `libedit.3.0` and `libreadline`  
  as links to `libedit.3`.
- `libedit.xcconfig` says which symbols `libedit.3.tbd` has: those of `readline.h` and `histedit.h`  
  (`OTHER_TAPI_FLAGS`: `-extra-public-header readline.h histedit.h`), without the names of the project's `unexports`.

---

### Symbols of the other `.tbd`s

**Files:**

- `helpers/header_syms.py`
- `lib/libs.sh`
- `data/symbols/libobjc-extra.txt`

**Source:**

- the apple-oss project of `data/manifests/` that builds the library ([zlib](https://github.com/apple-oss-distributions/zlib/tree/zlib-100.120.1), [bzip2](https://github.com/apple-oss-distributions/bzip2/tree/bzip2-49), [libxml2](https://github.com/apple-oss-distributions/libxml2/tree/libxml2-39.10), [libxslt](https://github.com/apple-oss-distributions/libxslt/tree/libxslt-21.13), [expat](https://github.com/apple-oss-distributions/expat/tree/expat-47), [ncurses](https://github.com/apple-oss-distributions/ncurses/tree/ncurses-79), [libffi](https://github.com/apple-oss-distributions/libffi/tree/libffi-40),  
  [libedit](https://github.com/apple-oss-distributions/libedit/tree/libedit-65), [libutil](https://github.com/apple-oss-distributions/libutil/tree/libutil-73), [libarchive](https://github.com/apple-oss-distributions/libarchive/tree/libarchive-167.120.3), [libresolv](https://github.com/apple-oss-distributions/libresolv/tree/libresolv-96), ...): its installed headers and its export list where it has one  
  (`libz.exp`, `unexports`, `libutil.exports`, `libxslt.exp`, ...)
- the libraries of macOS 10.14 and 10.15 that differ: [libffi-18.1](https://github.com/apple-oss-distributions/libffi/tree/libffi-18.1) (`libffi.xcodeproj`,  
  `libffi-exports.sym`), [libxslt-16.5](https://github.com/apple-oss-distributions/libxslt/tree/libxslt-16.5) and [libxslt-16.9](https://github.com/apple-oss-distributions/libxslt/tree/libxslt-16.9)  
  (`Configurations/libxslt.xcconfig`, `libxslt.xcodeproj`)
- [Clang's documentation of the `availability` attribute](https://clang.llvm.org/docs/AttributeReference.html#availability)

**Details:**

The symbols of each library of `/usr/lib` other than libSystem (`libz.tbd`, `libxml2.tbd`, ...):  
the functions and variables that the headers installed from its project declare (clang AST),  
narrowed to the project's export list where it has one.  
The scans of these headers (and of the frameworks, `helpers/header_syms.py`) leave out a declaration whose availability attribute  
names a later macOS release than that of the Open SDK (`API_AVAILABLE(macos(11.0))`, clang's `AvailabilityAttr`):
- Such a declaration comes from a source that is newer than the release: a fixed tag, or the additions to CF-1153.18 of `data/CF/`  
  (`CFBundleIsArchitectureLoadable` in the `CoreFoundation.tbd` of macOS 10.15). The release does not export it.
- A release counts with its point releases (its manifest has the tags of the newest one): only major and minor are compared, so a name of 10.15.4  
  is in the Open SDK of macOS 10.15. The lists of Apple's documentation (`data/symbols/doc/`) are read the same way.
- The header keeps the declaration: with a lower deployment target clang warns about its use.

Per library:
- libobjc: the headers of [objc4](https://github.com/apple-oss-distributions/objc4/tree/objc4-951.7), and the functions that the compiler calls without a public declaration (`libobjc-extra.txt`,  
  with the file of objc4 for each name). For `@property` these are `objc_setProperty_atomic`, `objc_setProperty_nonatomic`, their `_copy`  
  variants and `objc_copyCppObjectAtomic`: `runtime/objc-abi.h` declares them for macOS 10.8 and later, and Clang calls them  
  ([`CGObjCMac.cpp`](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.6/clang/lib/CodeGen/CGObjCMac.cpp)).
  - The core SDKs of the other platforms have `libobjc.A.tbd` and `libobjc.tbd` (step stubs,  
    `lib/libs.sh`: `libs_libobjc`); the macOS core  
    SDK has neither. The headers are scanned with the runtime that Clang picks for the target.  
    objc4 has no `_stret`, `_fpret` and `_fp2ret`  
    functions on arm64 ([`runtime/message.h`](https://github.com/apple-oss-distributions/objc4/blob/objc4-951.7/runtime/message.h),  
    [`objc-msg-arm64.s`](https://github.com/apple-oss-distributions/objc4/blob/objc4-951.7/runtime/Messengers.subproj/objc-msg-arm64.s)),  
    so the `.tbd` leaves them out for `arm64`, `arm64e` and `arm64_32`. `objc_release_x0` is only for arm64  
    ([`NSObject.mm`](https://github.com/apple-oss-distributions/objc4/blob/objc4-951.7/runtime/NSObject.mm)),  
    so `x86_64` lacks it.
- libxml2: the whole export list of the project, `Pregenerated Files/libxml2.exp` (`EXPORTED_SYMBOLS_FILE` in  
  `Configurations/libxml2.xcconfig`), not the headers.
- expat: the headers, scanned with `-DXML_DTD=1 -DXML_GE=1` (`OTHER_TAPI_FLAGS` in `expat.xcodeproj`).
- ncurses: the headers, scanned with `-DTAPI` (`COMMON_TAPI_FLAGS` in `xcodeconfig/base.xcconfig`).  
  With it `curses.h` declares each function a second time with the `$NCURSES60` name (`ifTAPI` in `curses.head`);  
  programs that use the 15.0 ABI (`NCURSES_EXPORT_ABI60` in the same header) reference these names.
- libffi: `ffi.h` and `tramp.h` (a Public header in `libffi.xcodeproj`; libffi-27 of macOS 11.3 and the libffi of 10.15 have no `tramp.h`).  
  libffi of macOS 10.14 (`libffi-18.1`): the Public headers of `libffi.xcodeproj` (`include/*.h` and `powerpc/ppc-darwin.h`, installed in  
  `/usr/include/ffi`), and the symbols of its `EXPORTED_SYMBOLS_FILE`, `libffi-exports.sym`.
- libxslt, libexslt: the export lists `Pregenerated Files/libxslt.exp` and `libexslt.exp`; the libxslt of macOS 10.14 and 10.15 has none  
  (its `Configurations/libxslt.xcconfig` sets no `EXPORTED_SYMBOLS_FILE`): the Public headers of `libxslt.xcodeproj` that the Open SDK installs.
- libcurl: the headers of the list that the tag of curl has (`urlapi.h` and the later ones are newer than macOS 10.14).
- libpcap: the headers of `pcap/` are those of its Xcode project's Headers phase (Private, `PRIVATE_HEADERS_FOLDER_PATH` `/usr/include/pcap`;  
  older tags have more files in `pcap/`).  
  The symbols (scanned with `-DINET6=1`, as `libpcap/config.h` defines it): `pcap.h`, `pcap-namedb.h` and the headers of `pcap/` that they include with functions, `pcap/pcap.h`,  
  `pcap/bpf.h` and `pcap/namedb.h`. The functions of the last two are built into the library: `bpf_dump.c`, `bpf_filter.c`,  
  `bpf_image.c`, `etherent.c` and `nametoaddr.c` are in the sources of the target of [`libpcap.xcodeproj`](https://github.com/apple-oss-distributions/libpcap/blob/libpcap-146/libpcap.xcodeproj/project.pbxproj)  
  and in `COMMON_C_SRC` of [`libpcap/Makefile`](https://github.com/apple-oss-distributions/libpcap/blob/libpcap-146/libpcap/Makefile).
- libresolv: the headers of the project and its `installapi.h`, as the project's own build does (`libresolv.xcconfig`,  
  with `-D__BIND_INSTALLAPI`), and the Private header `dns_private.h` (`libresolv.xcodeproj`; not installed in the Open SDK).

**Not in the Open SDK:** names declared with hidden visibility (`#pragma GCC visibility push(hidden)`): they are not exported.

---

### Symbols of `libiconv.2.tbd`

**Files:**

- `data/symbols/libiconv.txt`
- `lib/stubs.sh` (`stubs_libiconv`)

**Source:**

- apple-oss [libiconv](https://github.com/apple-oss-distributions/libiconv/tree/libiconv-115.120.2): its public headers

**Details:**

The functions and the variable that a program can link from libiconv, as the headers declare them:
- `citrus/iconv.h`: `iconv`, `iconv_open`, `iconv_close`, `__iconv_get_list`, `__iconv_free_list`, `__iconv`,  
  `iconv_open_into`, `libiconv_set_relocation_prefix`, `iconvlist`, `iconv_canonicalize`, `iconvctl`, `_libiconv_version`  
  (a C name: the symbol is `__libiconv_version`);
- `libcharset/localcharset.h`: `locale_charset`;
- `libcharset/libcharset.h`: `libcharset_set_relocation_prefix`.

---

### `liblzma.5.tbd`

**Files:**

- `lib/libs.sh` (`libs_lzma`)
- `lib/fetch.sh` (`fetch_xz`)
- `data/manifests/` (the `xz` line)
- `data/libraries.txt`

**Sources:**

- xz ([tukaani-project/xz](https://github.com/tukaani-project/xz), upstream): tag [`v5.0.8`](https://github.com/tukaani-project/xz/tree/v5.0.8) (pinned to its commit in the manifest): [`src/liblzma/api`](https://github.com/tukaani-project/xz/tree/v5.0.8/src/liblzma/api),  
  [`src/liblzma/Makefile.am`](https://github.com/tukaani-project/xz/blob/v5.0.8/src/liblzma/Makefile.am), [`COPYING`](https://github.com/tukaani-project/xz/blob/v5.0.8/COPYING);  
  tag [`v5.2.13`](https://github.com/tukaani-project/xz/tree/v5.2.13): [`src/liblzma/liblzma_generic.map`](https://github.com/tukaani-project/xz/blob/v5.2.13/src/liblzma/liblzma_generic.map) (and later releases)
- apple-oss [libarchive](https://github.com/apple-oss-distributions/libarchive/tree/libarchive-167.120.3): [`config.h`](https://github.com/apple-oss-distributions/libarchive/blob/libarchive-167.120.3/config.h), [`libarchive.xcodeproj`](https://github.com/apple-oss-distributions/libarchive/tree/libarchive-167.120.3/libarchive.xcodeproj)
- [libtool](https://www.gnu.org/software/libtool/): the install name of `-version-info`

**Details:**

The library of xz, only in the full Open SDK (step `libs`); liblzma is in the public domain (`COPYING`).
- Why 5.0.8: liblzma keeps the ABI of 5.0 in every later `liblzma.5`  
  (`src/liblzma/liblzma_generic.map` of later releases lists these names under `XZ_5.0`),  
  and the `config.h` of libarchive has no `HAVE_LZMA_STREAM_ENCODER_MT`,  
  the first function of 5.2. The releases 5.6.0 and 5.6.1 are avoided.
- That macOS has the library: `libarchive.xcodeproj` links `liblzma.tbd`.
- The symbols: the functions that `lzma.h` and `lzma/*.h` of `src/liblzma/api` declare (clang AST);  
  they are the `XZ_5.0` node of the map of xz 5.2.13.
- The install name `/usr/lib/liblzma.5.dylib`, current version 6.8 and compatibility version 6: libtool's values  
  for `-version-info 5:8:0` (`src/liblzma/Makefile.am`). The `otool -L` output in  
  [openai/codex issue 28402](https://github.com/openai/codex/issues/28402) also has compatibility version 6.0.0  
  (and current version 6.3.0).

**Not in the Open SDK:** `lzma.h`: the Open SDK has no header of liblzma; a program uses the one of its own xz.

---

### Symbols of libc++ and libc++abi

**Files:**

- `helpers/cxx_syms.py`
- `helpers/cxx_derived_syms.py`
- `data/libcxx-abi.txt`
- `data/symbols/libcxx-abi-4.0.0.txt`
- `data/symbols/libcxx-extra.txt`
- `data/symbols/libcxxabi-typed-new.txt`
- `data/symbols/ios-cxx-introduced.txt` (iPhoneOS 10.3 only)

**Source:**

- [LLVM](https://github.com/llvm/llvm-project/tree/llvmorg-4.0.0) 4.0.0: [`libcxx/lib/abi/x86_64-apple-darwin16.0.0.abilist`](https://github.com/llvm/llvm-project/blob/llvmorg-4.0.0/libcxx/lib/abi/x86_64-apple-darwin16.0.0.abilist) (macOS 10.12 to 10.14)
- [LLVM](https://github.com/llvm/llvm-project/tree/llvmorg-21.1.8), the release of the libc++ (21.1.8, the default of macOS 26.5; `data/libcxx-versions.txt` has the others):  
  [`libcxx/src/`](https://github.com/llvm/llvm-project/tree/llvmorg-21.1.8/libcxx/src) (the i386 list), [`libcxx/lib/abi/*.abilist`](https://github.com/llvm/llvm-project/tree/llvmorg-21.1.8/libcxx/lib/abi), [`libcxxabi/lib/*.exp`](https://github.com/llvm/llvm-project/tree/llvmorg-21.1.8/libcxxabi/lib),  
  [`libcxxabi/src/CMakeLists.txt`](https://github.com/llvm/llvm-project/blob/llvmorg-21.1.8/libcxxabi/src/CMakeLists.txt), [`libcxxabi/src/vendor/apple/shims.cpp`](https://github.com/llvm/llvm-project/blob/llvmorg-21.1.8/libcxxabi/src/vendor/apple/shims.cpp),  
  [`libcxxabi/src/stdlib_new_delete.cpp`](https://github.com/llvm/llvm-project/blob/llvmorg-21.1.8/libcxxabi/src/stdlib_new_delete.cpp) (the weak definitions),  
  [`libcxx/lib/weak.exp`](https://github.com/llvm/llvm-project/blob/llvmorg-21.1.8/libcxx/lib/weak.exp), [`libcxx/src/CMakeLists.txt`](https://github.com/llvm/llvm-project/blob/llvmorg-21.1.8/libcxx/src/CMakeLists.txt)

**Details:**

- The symbols: the ABI lists `*.abilist` and `*.exp`.
- libc++ re-exports the names of the `.exp` files of libc++abi, but not those of `libcxxabi/lib/symbols-not-reexported.exp`  
  (LLVM 19 and later; `libcxxabi/src/CMakeLists.txt`: `export_symbols`, `reexport_symbols`): they are only in `libc++abi.tbd`.
- The extra list says which header needs which symbol.
- macOS 10.12, 10.13 and 10.14: the libc++ of those releases is of the time of LLVM 4.0, so the stub has only the names that
  [`libcxx/lib/abi/x86_64-apple-darwin16.0.0.abilist`](https://github.com/llvm/llvm-project/blob/llvmorg-4.0.0/libcxx/lib/abi/x86_64-apple-darwin16.0.0.abilist)
  of `llvmorg-4.0.0` lists as defined (`data/symbols/libcxx-abi-4.0.0.txt`, `data/libcxx-abi.txt`; `llvmorg-5.0.0` has the same names). It is LLVM's own ABI list, not Apple's:
  a filter for the names of the LLVM 16.0.6 list, not a source of names. For macOS 10.9 to 10.11 LLVM has no list of their time (the oldest,  
  `libcxx/lib/abi/3.9/x86_64-apple-darwin16.abilist` of `llvmorg-4.0.0`, is of 2016, the time of 10.12) and none was  
  checked for macOS 10.15, so those stubs keep the names of 16.0.6. No public source says which LLVM release Apple's libc++ was made from:
  Apple's release pages list no libc++, and the mapping of Apple's clang to LLVM is not public after Xcode 6.
- i386 (macOS 10.9 to 10.13) and arm64_32 (watchOS): LLVM has `*.abilist` files for x86_64 and arm64 Apple targets,  
  none for these two.  
  `helpers/cxx_derived_syms.py` derives each list from a reference, x86_64 for i386 and arm64 for arm64_32: it compiles  
  `libcxx/src` (as the  
  dylib is built: hidden visibility, the headers of the Open SDK; `-std=c++23` for LLVM with `expected.cpp`,  
  else `-std=c++20`) for both  
  architectures and takes the exported (not "private external") names of the builds.  
  A name that mentions a type of another width  
  (`ptrdiff_t`: `l` on x86_64, `i` on i386; `streamsize`, `time_t` durations, `basic_streambuf::setbuf(char*, long)`) exists in only one build.  
  The derived list is the reference `*.abilist` without the names that only the reference build defines,  
  plus the names that only the derived  
  build defines (except the debug-mode names `__libcpp_db...`, which the lists do not have).
  - i386, with LLVM 16.0.6: 77 of the 80 names that only the x86_64 build defines are in the list,  
    and 79 names only the i386 build defines, so  
    the derivation is exact for 77 names and adds two debug-mode names that are left out by hand.
  - arm64_32: type information is unique there, but not on arm64 (libc++ compares names on 64-bit Apple arm64),  
    so the arm64 list lacks many  
    `typeinfo` symbols that the x86_64 list has. A `typeinfo` or type name symbol that only the arm64_32 build  
    defines is taken only if the  
    x86_64 list has it. This leaves out 12 names that the builds define and no list has:  
    the `__ZTS` names of `time_get`, `time_put`,  
    `money_get` and `money_put` (`char`, `wchar_t`),  
    `num_get_base`, `num_put_base`, `time_get_storage` and `time_get_c_storage`.
  - Chosen by the generator: the derivation itself. No public list of the symbols of Apple's libc++  
    for arm64_32 exists.
- Four typed `operator new`/`operator delete` (with `std::__type_descriptor_t`): `shims.cpp`  
  (LLVM 19 and later; the file does not exist in LLVM 18 and earlier). The file has ten. Checked on macOS 27.3:  
  the six with `std::nothrow_t` or a size for `delete` are not there, so the Open SDK leaves them out.  
  The libc++ headers do not declare them. They are in `libc++abi.tbd` and re-exported by `libc++.tbd` (chosen by the  
  generator: `shims.cpp` speaks of the system libc++, and no re-export list of `libcxxabi/lib` names them).
- `weak-symbols`: the 20 names of `libcxxabi/lib/new-delete.exp`. `stdlib_new_delete.cpp` defines these operators as weak, so that a  
  program can replace them. With `weak-symbols` in the stub, the linker records that the program overrides them, and the dylibs call the  
  program's operators too.
  - The four typed operators are normal symbols: `shims.cpp` does not define them as weak.
  - Chosen by the generator: the 16 names of type information in `libcxx/lib/weak.exp` are normal symbols, although  
    `libcxx/src/CMakeLists.txt` passes that list to the linker of libc++ with `-force_symbols_weak_list`.

**Chosen by the generator:**

- the libc++ of macOS 10.12 to 10.14 is of the time of LLVM 4.0, so its stub has only the names of the list of `llvmorg-4.0.0`;
- the list of `x86_64-apple-darwin16` (macOS 10.12) is used for 10.14 too;
- the four typed operators are exports of libc++abi that `libc++.1` re-exports.

---

### libstdc++ (GCC 4.2.1)

**Files:**

- `lib/cxx.sh`
- `data/libraries.txt`
- `helpers/write_licenses.py`

**Sources:**

- apple-oss [libstdcxx](https://github.com/apple-oss-distributions/libstdcxx/tree/libstdcxx-104.1) `libstdcxx-104.1` (macOS 10.10 to 10.13) and [`libstdcxx-60`](https://github.com/apple-oss-distributions/libstdcxx/tree/libstdcxx-60) (macOS 10.9):
  [`include/c++/4.2.1/`](https://github.com/apple-oss-distributions/libstdcxx/tree/libstdcxx-104.1/include/c++/4.2.1),
  [`exports/libstdcxx-.exp`](https://github.com/apple-oss-distributions/libstdcxx/blob/libstdcxx-104.1/exports/libstdcxx-.exp), [`exports/libstdcxx-i386.exp`](https://github.com/apple-oss-distributions/libstdcxx/blob/libstdcxx-104.1/exports/libstdcxx-i386.exp),
  [`libstdcxx.xcodeproj/project.pbxproj`](https://github.com/apple-oss-distributions/libstdcxx/blob/libstdcxx-104.1/libstdcxx.xcodeproj/project.pbxproj), [`doc/libstdcxx.txt`](https://github.com/apple-oss-distributions/libstdcxx/blob/libstdcxx-104.1/doc/libstdcxx.txt)
- `src/new_op.cc`, `new_opnt.cc`, `new_opv.cc`, `new_opvnt.cc` and `src/del_op*.cc` of [`src/`](https://github.com/apple-oss-distributions/libstdcxx/tree/libstdcxx-104.1/src): the weak definitions
- the archived release pages of macOS 10.9.5 and 10.10.5 to 10.13.6 name the tags ([Manifests](#manifests))

**Details:**

libstdc++ is the C++ library of the GNU compiler collection (version 4.2.1) that Apple's SDKs had up to macOS 10.13; programs for old Macs
use it with `-stdlib=libstdc++` (OSXCross takes it for deployment targets before 10.9). The Open SDK has the same files: `usr/include/c++/4.2.1`
(`<iostream>`, `<string>`, ...) and the link stubs `libstdc++.6.0.9.tbd` with the links `libstdc++.6.tbd` and `libstdc++.tbd`.
- The headers are `include/c++/4.2.1/` of the project (550 files); the two tags differ in two files that matter for arm64 only, so
  the tag of the release is used (libstdcxx-60 for macOS 10.9, libstdcxx-104.1 after). `cxxabi.h` and `__cxxabi_config.h` of libc++abi (LLVM 16.0.6) are in `usr/include`,
  as libstdc++'s `<stdexcept>` includes `<cxxabi.h>`. The SDK of iOS 4.2 has libstdcxx-53.4 instead ([there](#iphoneos-42-sdk-armv6-and-armv7)).
- The symbols: the Xcode project links the dylib with `EXPORTED_SYMBOLS_FILE = exports/libstdcxx-<arch>.exp`: mangled names, one per line;
  the Open SDK takes the lines without comments, sorted and unique (3267 names for each of x86_64 and i386).
- `weak-symbols`: the eight `operator new` and `operator delete` of the export lists, which `src/new_op*.cc` and `src/del_op*.cc` define with  
  `__attribute__((__weak__))`. Chosen by the generator: the type information in  
  [`exports/weak.exp`](https://github.com/apple-oss-distributions/libstdcxx/blob/libstdcxx-104.1/exports/weak.exp) is listed as normal symbols, although the project links with `-force_symbols_weak_list` and that file.
- The install name `/usr/lib/libstdc++.6.dylib`, the compatibility version 7 and the product `libstdc++.6.0.9.dylib` are those of the Xcode project;
  its current version is `RC_ProjectSourceVersion`, the number of the tag (`60` or `104.1`).
- Chosen by the generator: macOS 10.14 and 10.15 have no libstdc++ in the Open SDK, though `release.json` of `macos-10146` and `macos-10156`  
  lists `libstdcxx-104.1`.

**License:** the headers carry the GNU GPL version 2 or later with the "special exception" of libstdc++ (they may be used as part of a free
software library without restriction); `doc/libstdcxx.txt` is the text of the GPL 2, copied as `LICENSE.txt` of the licenses of the SDK
(`write_licenses.py`). The exact wording of the exception in the files is that of GCC 4.2, not of the later GCC Runtime Library Exception.

---

### libkeymgr

**Files:**

- `lib/stubs.sh` (`stubs_keymgr`)
- `data/manifests/` (macOS 10.9 to 10.15)
- `data/symbols/libsystem-extra.txt`
- `helpers/write_licenses.py`

**Sources:**

- apple-oss [keymgr](https://github.com/apple-oss-distributions/keymgr/tree/keymgr-28) `keymgr-28` (macOS 10.9 to 10.13), `keymgr-30` (10.14, 10.15):
  [`keymgr.c`](https://github.com/apple-oss-distributions/keymgr/blob/keymgr-28/keymgr.c), [`keymgr.h`](https://github.com/apple-oss-distributions/keymgr/blob/keymgr-28/keymgr.h),
  [`keymgr.xcodeproj/project.pbxproj`](https://github.com/apple-oss-distributions/keymgr/blob/keymgr-28/keymgr.xcodeproj/project.pbxproj), [`COPYING`](https://github.com/apple-oss-distributions/keymgr/blob/keymgr-28/COPYING)
- apple-oss [Libsystem](https://github.com/apple-oss-distributions/Libsystem/tree/Libsystem-1197.1.1) `Libsystem-1197.1.1` (macOS 10.9): [`optionallibs`](https://github.com/apple-oss-distributions/Libsystem/blob/Libsystem-1197.1.1/optionallibs), [`init.c`](https://github.com/apple-oss-distributions/Libsystem/blob/Libsystem-1197.1.1/init.c)
- apple-oss [Libc](https://github.com/apple-oss-distributions/Libc/tree/Libc-997.90.3) `Libc-997.90.3` (macOS 10.9): [`i386/gen/mcount.s`](https://github.com/apple-oss-distributions/Libc/blob/Libc-997.90.3/i386/gen/mcount.s), [`x86_64/gen/mcount.s`](https://github.com/apple-oss-distributions/Libc/blob/Libc-997.90.3/x86_64/gen/mcount.s), [`stdlib/FreeBSD/setenv.c`](https://github.com/apple-oss-distributions/Libc/blob/Libc-997.90.3/stdlib/FreeBSD/setenv.c)
- [xnu](https://github.com/apple-oss-distributions/xnu/tree/xnu-2422.115.4) `xnu-2422.115.4` (macOS 10.9): [`libsyscall/custom/errno.c`](https://github.com/apple-oss-distributions/xnu/blob/xnu-2422.115.4/libsyscall/custom/errno.c)
- [distribution-macOS](https://github.com/apple-oss-distributions/distribution-macOS) `release.json` of the point releases named under Manifests: the tag of keymgr (macOS 11.3 lists `keymgr-31` too, but needs no startup object: not used)

**Details:**

libkeymgr is a small library of libSystem (the Xcode project installs it as `/usr/lib/system/libkeymgr.dylib` with `-umbrella System`, and `Libsystem/optionallibs` names it),
so a program links its functions through `libSystem.B.tbd`. `gcrt1.o` of Csu (programs built with `-pg` for a target below 10.9) calls `__keymgr_dwarf2_register_sections`.
- The project has no export list: it exports what `keymgr.c` defines, as the project builds it (without `WANT_TLS_SPIS`, which the project does not define):
  the `_keymgr_*_processwide_ptr*` functions, `__keymgr_dwarf2_register_sections`, `__keymgr_initializer` and, in `keymgr-28`, the data `__keymgr_global`.
  The generator compiles `keymgr.c` for each architecture of the SDK and takes the `.globl` symbols of the assembler text.
- `-pg` needs four more names that no header declares: `mcount` (`Libc/i386/gen/mcount.s`, `Libc/x86_64/gen/mcount.s`), `_mach_init_routine` (`Libsystem/init.c`),
  `__cthread_init_routine` (`Libc/stdlib/FreeBSD/setenv.c`) and `_errno` (`xnu/libsyscall/custom/errno.c`); they are in `data/symbols/libsystem-extra.txt` with these files.

**License:** GPL 2 or later with an exception for linking (`COPYING` and the notice of `keymgr.c`).

---

### Startup objects (Csu)

**Files:**

- `helpers/write_csu_objects.py`
- `lib/stubs.sh`
- `lib/fetch.sh`
- `helpers/write_licenses.py`
- `data/manifests/` (macOS 10.9 to 10.15)

**Sources:**

- apple-oss [Csu](https://github.com/apple-oss-distributions/Csu/tree/Csu-85) `Csu-79` (macOS 10.9), `Csu-85` (10.10 to 10.14), `Csu-88` (10.15):  
  [`Makefile`](https://github.com/apple-oss-distributions/Csu/blob/Csu-85/Makefile), [`start.s`](https://github.com/apple-oss-distributions/Csu/blob/Csu-85/start.s),  
  [`crt.c`](https://github.com/apple-oss-distributions/Csu/blob/Csu-85/crt.c), [`dyld_glue.s`](https://github.com/apple-oss-distributions/Csu/blob/Csu-85/dyld_glue.s),  
  [`icplusplus.c`](https://github.com/apple-oss-distributions/Csu/blob/Csu-85/icplusplus.c)
- [Clang](https://github.com/llvm/llvm-project/tree/llvmorg-23.1.6) 23.1.6: [`clang/lib/Driver/ToolChains/Darwin.cpp`](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.6/clang/lib/Driver/ToolChains/Darwin.cpp) (`addStartObjectFileArgs`)
- apple-oss [ld64](https://github.com/apple-oss-distributions/ld64/tree/ld64-819.6) `ld64-819.6`:  
  [`src/ld/Options.cpp`](https://github.com/apple-oss-distributions/ld64/blob/ld64-819.6/src/ld/Options.cpp), [`src/ld/PlatformSupport.cpp`](https://github.com/apple-oss-distributions/ld64/blob/ld64-819.6/src/ld/PlatformSupport.cpp)
- [distribution-macOS](https://github.com/apple-oss-distributions/distribution-macOS) `release.json` of the point releases named under Manifests: the tag of Csu

**Details:**

A program for a deployment target below macOS 10.8 starts in code of its own, not in `main`: the compiler adds a startup object to the link,  
`-lcrt1.10.6.o` for an executable for 10.6 or 10.7, for example. If the SDK has no such file, ld64 warns  
`Csu support file -lcrt1.10.6.o not found, changing to target macOS 10.8 where it is not needed` and links for 10.8 (`ld64`, `Options.cpp`; `PlatformSupport.cpp` has 10.8 as its lowest macOS).  
The SDK has the objects that Apple's open source project Csu builds, in `usr/lib`.
- Which object a deployment target needs (Clang, `addStartObjectFileArgs`; the same for the other drivers that follow it):
  - executable: `crt1.o` below 10.5, `crt1.10.5.o` for 10.5, `crt1.10.6.o` for 10.6 and 10.7, none from 10.8
  - `-dynamiclib`: `dylib1.o` below 10.5, `dylib1.10.5.o` for 10.5
  - `-bundle`: `bundle1.o` below 10.6
  - `-pg`: `gcrt1.o` below 10.9 (the Makefiles of Csu-79 and Csu-85 build it, that of Csu-88 does not, though its `crt.c` still describes it)
- An SDK has the objects that a deployment target from its lowest one (`--min-deployment-target`, `SDKSettings.json`) up to its release needs;  
  none if that is 10.9 or later. So the rule is a function of the lowest target (`helpers/write_csu_objects.py`, `needed`); no SDK of Apple's was looked at.
  - The SDKs of macOS 10.9 to 10.15 have a lowest target of 10.6 by default: `crt1.10.6.o`, and `gcrt1.o` (10.9 to 10.14: the Makefile of the Csu of 10.15 does not build it).
  - The other SDKs have none by default; a lower minimum is accepted only for the releases whose manifest has Csu (10.9 to 10.15).
- The objects are made as the `Makefile` of Csu makes them (the rules `crt1.v3.o` for `crt1.10.6.o`, `crt1.v2.o` for `crt1.10.5.o`, `crt1.v1.o` for `crt1.o`,  
  `dylib1.v2.o`, `dylib1.v1.o`, `bundle1.v1.o`, `gcrt1.o`): its sources, `-Os`, its `-mmacosx-version-min` and `-D` flags, for i386 and x86_64  
  (the Macs with arm64 start at 11.0 and need none); the Open SDK uses the tag of the release (`release.json`).  
  The Makefile joins the objects of the sources of a rule with `clang -r`, which needs ld64; the generator joins the assembler text of the sources and assembles it,  
  so that its clang is the only tool it needs. An SDK with two architectures gets a fat file.
- The sources carry the APSL 1.1 notice (`crt.c`, `start.s`) or the APSL 2.0 notice; `LICENSES.md` of the SDK lists Csu if the SDK has an object of it.

**Not in the Open SDK:** `lazydylib1.o` (only `-lazy_library` of a program asks for it; neither Clang nor ld64 adds it for a deployment target) and `crt0.o`  
(for `-static` programs, installed in `/usr/local/lib`, not in the SDK).

**Checks:** a `-pg` program for the target 10.6 links with the SDKs of macOS 10.9 and 10.13 (i386 and x86_64) and runs;  
`tests/run.sh` builds the test programs for the lowest target of the SDK (and with `--target` for others), runs them on a Mac, and fails on the warning `Csu support file ... not found`;  
`tests/sdk-check.sh` looks for the objects.

---

### libc++ release of each macOS release

**Files:**

- `data/releases.txt`
- `data/libcxx-versions.txt`

**Source:**

- [LLVM](https://github.com/llvm/llvm-project/tree/llvmorg-22.1.8) 22.1.8: the availability table [`libcxx/include/__configuration/availability.h`](https://github.com/llvm/llvm-project/blob/llvmorg-22.1.8/libcxx/include/__configuration/availability.h)

**Details:**

Which release of libc++ each macOS release has; see the comment of `data/releases.txt`.

---

### Headers of the Open SDK

**Files:**

- `lib/headers.sh`
- `lib/stubs.sh` (CommonCrypto, launchd)
- `lib/libs.sh`
- `lib/frameworks.sh`
- `helpers/security_headers.py`

**Sources:**

- the apple-oss projects of `data/manifests/` (tag and commit pinned) and their own install scripts
- [Security](https://github.com/apple-oss-distributions/Security/tree/Security-59754.100.106) 59754.100.106: [`Security.xcodeproj`](https://github.com/apple-oss-distributions/Security/blob/Security-59754.100.106/Security.xcodeproj/project.pbxproj)

**Details:**

The headers are installed with the scripts of the projects themselves where they exist  
(xnu Makefiles, `Libc/xcodescripts/headers.sh`, `mach_install_mig.sh`,  
`AvailabilityVersions/availability`, ncurses `bootstrap_headers.sh`).

`mach-o/fat.h` (the structures of fat files) is the copy of cctools if that one has `struct fat_arch_64`  
(cctools-895 and later), else the one of xnu. xnu's copy lacks `FAT_MAGIC_64` and the structure,  
which `mach-o/arch.h` uses.

The SDKs before macOS 11 (10.9 to 10.15):
- `Availability.h`, `AvailabilityInternal.h`, `AvailabilityMacros.h`, `AvailabilityVersions.h`: generated like those of the later releases.
  The xnu tag of each of these releases has the first three in `EXTERNAL_HEADERS/`, and the AvailabilityVersions tags of the period ship only `availability.pl`
  (a verifier script, nothing to generate headers from; the tag 45.11 of macOS 10.15 also has a static `AvailabilityVersions.h`). xnu's copies were tried and
  do not work: they are older than what the projects of the release use (the macros `__API_AVAILABLE` with more platforms, `__OSX_AVAILABLE`
  forms in Libc, libplatform and libdispatch), so `tests/sdk-check.sh` fails for macOS 10.10 to 10.15 with them.
  The headers come from the DSL of AvailabilityVersions-138.7, cut after the release.
- `os/availability.h`: generated too; the SDKs of macOS 10.9 to 10.11 have no header that includes it, so they do not have it.
- `sys/_symbol_aliasing.h` is made by xnu's own script with the `availability.pl` generated from the same DSL.
- The os stand-in headers (`os/log.h` and the others, [below](#oslogh)) are installed only for the releases that have the API:
  `os/log.h` from macOS 10.14 (the xnu tag has `libkern/os/log.h` from 10.12, but only the sources of 10.14 name `_os_log_impl` and `os_log_type_enabled`,
  which its macros call, so the stub of 10.12 and 10.13 does not have them and the header is not installed there), `os/trace.h` where the xnu tag has `libkern/os/trace.h` (macOS 10.12), `os/activity.h` where
  `libsystem_asl` of the release includes it (`syslog/libsystem_asl.tproj/src/asl.c`, macOS 10.10) and the stand-in compiles (it needs the `os/object.h` of
  the libdispatch of macOS 10.12: the Open SDKs of macOS 10.10 and 10.11 have no `os/activity.h`, though their `asl.c` includes it), `os/signpost.h` from macOS 10.14
  (the page of `OSLog.signpostsEnabled` in Apple's online documentation names macOS 10.14; `os_log_create` names 10.12).
- `sysdir.h` is installed from macOS 10.12 ([below](#sysdirh)).

The full SDKs of macOS 11.3 to 13.3:
- A header that the later tags install and the tag of the release lacks is left out:
  `IOKit/IOMapTypes.h` (xnu-7195 of 11.3), `IOKit/pwr_mgt/IOPMAssertionCategories.h` (IOKitUser of 11.3 and 12.3),
  `ffi/tramp.h` (libffi-27 of 11.3), and `curl/options.h`, `curl/header.h`, `curl/websockets.h` where the curl tag has none.
- Security-59754.100.106 of macOS 11.3 has no `header_symlinks/macOS/Security`: its public headers are those with the attribute
  `Public` in the headers phase of the target `Security_osx` of `Security.xcodeproj`.

---

### Repairs of those headers

**Files:**

- `lib/headers.sh` (`headers_fixups`)
- `lib/cxx.sh`
- `helpers/legacy_availability.py`

**Sources:**

- none, own work
- [AvailabilityVersions-138.7](https://github.com/apple-oss-distributions/AvailabilityVersions/tree/AvailabilityVersions-138.7): `templates/AvailabilityInternalLegacy.h`
- [Security-58286.270.3.0.1](https://github.com/apple-oss-distributions/Security/tree/Security-58286.270.3.0.1) (macOS 10.14): `CMSDecoder.h`
- [GCC](https://github.com/gcc-mirror/gcc/tree/releases/gcc-16.1.0) 16.1.0:  
  [`gcc/coretypes.h`](https://github.com/gcc-mirror/gcc/blob/releases/gcc-16.1.0/gcc/coretypes.h)  
  (`enum flt_eval_method`),  
  [`gcc/config/aarch64/aarch64.cc`](https://github.com/gcc-mirror/gcc/blob/releases/gcc-16.1.0/gcc/config/aarch64/aarch64.cc)  
  (`aarch64_excess_precision`)

**Details:**

Each repair is shown in the code with the reason.  
Each repaired file carries a notice (APSL 2.0 section 2.2).

The legacy availability macros (`__OSX_AVAILABLE_BUT_DEPRECATED_MSG(__MAC_10_5, __MAC_10_13, ...)`) expand to a macro of  
`AvailabilityInternalLegacy.h`, which the template of AvailabilityVersions-138.7 has only for some pairs of releases: for a function of  
macOS 10.5 up to a deprecation in 10.12, not 10.13. `CMSDecoder.h` of the Security of macOS 10.14 names that pair, so `Security/Security.h` did not compile. A header of a framework that names such a  
macro gets its definition before its first `#include`, in the form of the template (`helpers/legacy_availability.py`).

`architecture/arm/math.h` stops with an error for a value of `__FLT_EVAL_METHOD__` that it does not know.  
GCC defines 16 for arm64 CPUs with `_Float16` instructions (`FLT_EVAL_METHOD_PROMOTE_TO_FLOAT16`,  
such as for arm64_32). `float` and `double` are then evaluated in their own type, so 16 is treated like 0.

---

### Additions to `math.h`

**Files:**

- `lib/headers.sh`

**Sources:**

- [LLVM](https://github.com/llvm/llvm-project/tree/llvmorg-23.1.6) 23.1.6: [`llvm/include/llvm/IR/RuntimeLibcalls.td`](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.6/llvm/include/llvm/IR/RuntimeLibcalls.td) (`DarwinExp10`, `DarwinSinCosStret`),
  [`llvm/lib/CodeGen/SelectionDAG/TargetLowering.cpp`](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.6/llvm/lib/CodeGen/SelectionDAG/TargetLowering.cpp) (`expandMultipleResultFPLibCall`), [`llvm/docs/LangRef.md`](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.6/llvm/docs/LangRef.md) (`llvm.sincospi`),
  [`llvm/test/CodeGen/X86/llvm.sincospi.ll`](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.6/llvm/test/CodeGen/X86/llvm.sincospi.ll),
  [`llvm/test/CodeGen/AArch64/llvm.sincospi.ll`](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.6/llvm/test/CodeGen/AArch64/llvm.sincospi.ll)
- Clang 23.1.6: [`clang/include/clang/Basic/Builtins.td`](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.6/clang/include/clang/Basic/Builtins.td) (`Sinpi`, `Cospi`, `Tanpi`),
  [`clang/test/CodeGen/libcall-declarations.c`](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.6/clang/test/CodeGen/libcall-declarations.c),
  [`clang/lib/Basic/Targets/AArch64.cpp`](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.6/clang/lib/Basic/Targets/AArch64.cpp) (`__FP_FAST_FMA`)
- apple-oss [Libm](https://github.com/apple-oss-distributions/Libm/tree/Libm-2026): [`Source/Intel/math.h`](https://github.com/apple-oss-distributions/Libm/blob/Libm-2026/Source/Intel/math.h) (`HUGE`),
  [`Source/ARM/math.h`](https://github.com/apple-oss-distributions/Libm/blob/Libm-2026/Source/ARM/math.h) and [`Source/ARM/fpclassify.c`](https://github.com/apple-oss-distributions/Libm/blob/Libm-2026/Source/ARM/fpclassify.c) (`fpclassify`)
- For `fpclassify`: LLVM 21.1.8: [`libcxx/include/math.h`](https://github.com/llvm/llvm-project/blob/llvmorg-21.1.8/libcxx/include/math.h) (`__builtin_fpclassify`)
- The C standard (C99, 7.12): the meaning of `FP_FAST_FMA` and `FP_FAST_FMAF`
- For `__sincos`: [XLA](https://github.com/openxla/xla) 22e95ac: [`xla/backends/cpu/codegen/builtin_symbols.cc`](https://github.com/openxla/xla/blob/22e95ac1961ad38350221f4c4927f4d311d4a141/xla/backends/cpu/codegen/builtin_symbols.cc),
  [GDL](https://github.com/gnudatalanguage/gdl) b19de20: [`src/ssrfpack.c`](https://github.com/gnudatalanguage/gdl/blob/b19de20456aa3ae27ddaa7a37de93ca076487d49/src/ssrfpack.c),
  LLVM 23.1.6: [`llvm/lib/IR/RuntimeLibcalls.cpp`](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.6/llvm/lib/IR/RuntimeLibcalls.cpp) and [`llvm/lib/CodeGen/SelectionDAG/LegalizeDAG.cpp`](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.6/llvm/lib/CodeGen/SelectionDAG/LegalizeDAG.cpp) (`__sincos_stret`)

**Details:**

The published Libm lacks these declarations and macros:
- `__exp10` and `__exp10f`, which Clang calls for `exp10` and `pow(10, x)`.  
  Their names and signatures are those of `RuntimeLibcalls.td`.
- `__sinpi`, `__cospi`, `__tanpi` and their `float` variants (not on i386): the names, the signatures and the header `math.h`  
  are those of Clang's `Builtins.td`; `libcall-declarations.c` declares them. For `__tanpi`, "not on i386" is chosen by the  
  generator, as for `__sinpi`.
- `__sincospi` and `__sincospif` (not on i386): `RuntimeLibcalls.td` names them. LLVM calls them with the value and a pointer for  
  each result, and expects no return value (`TargetLowering.cpp`). The first result is the sine, the second one the cosine  
  (`LangRef.md`). The tests `llvm.sincospi.ll` show the calls for macOS 10.9.
- `__sincos` and `__sincosf` (not on i386): XLA names the type of `__sincos` on Apple systems, `void (*)(double, double *, double *)`,  
  and also uses `__sincosf`, without its type: the declaration with `float` is derived from that of `__sincos`. GDL maps `sincos(x, s, c)` and `sincosf(x, s, c)` to them for macOS 10.9 and later, so the order  
  is that of `sincos`: the sine, then the cosine. No source says that libSystem exports them, so they are inline functions,  
  written here, that call `__sincos_stret` and `__sincosf_stret`. LLVM shows what these return: two values  
  (`RuntimeLibcalls.cpp`), first the sine, then the cosine (`LegalizeDAG.cpp`). For x86_64 LLVM describes the result of  
  `__sincosf_stret` as a vector of two `float`; a C structure of two `float` is returned in the same register.
- `FP_FAST_FMA` and `FP_FAST_FMAF` for arm64: C defines them if `fma` is about as fast as a multiplication and an addition.  
  They get the values of `__FP_FAST_FMA` and `__FP_FAST_FMAF`, if the compiler predefines these (Clang does for arm64).
- `HUGE` for arm64: `MAXFLOAT`, under the same conditions as in Libm's `math.h` for Intel.
- `fpclassify` for arm64: Libm's ARM `math.h` calls `__fpclassifyf`, `__fpclassify` and `__fpclassifyl`. Libm defines the first  
  two for 32-bit ARM. No source says that libSystem has any of them on arm64. The Open SDK uses `__builtin_fpclassify` instead,  
  with the `FP_*` macros in the order that libc++'s `math.h` uses. The compiler then generates the code itself. The declarations  
  are removed there, so the stub of libSystem does not list the functions for arm64.
- The Intel `math.h` of the simulators is changed in the same way. `isnan`, `isinf`, `isfinite`, `isnormal` and `signbit` are inline  
  functions there with `-ffast-math` too, as in the ARM `math.h`.

**Not in the Open SDK:** the functions for `_Float16` (`__sqrtf16`, ...): no source for their declarations was found.

---

### `TargetConditionals.h`

**Files:**

- `data/headers/usr/include/TargetConditionals.h` (macOS SDKs)
- `data/headers-embedded/usr/include/TargetConditionals.h` (the SDKs of the other platforms)

**Sources:**

- [CarbonHeaders-18.1](https://github.com/apple-oss-distributions/CarbonHeaders/tree/CarbonHeaders-18.1): [`TargetConditionals.h`](https://github.com/apple-oss-distributions/CarbonHeaders/blob/CarbonHeaders-18.1/TargetConditionals.h)
- the apple-oss projects [dyld](https://github.com/apple-oss-distributions/dyld/tree/dyld-1378), [CF](https://github.com/apple-oss-distributions/CF/tree/CF-1153.18), [Security](https://github.com/apple-oss-distributions/Security/tree/Security-61901.120.67), [libmalloc](https://github.com/apple-oss-distributions/libmalloc/tree/libmalloc-812.100.31), [xnu](https://github.com/apple-oss-distributions/xnu/tree/xnu-12377.121.6), [mDNSResponder](https://github.com/apple-oss-distributions/mDNSResponder/tree/mDNSResponder-2881.120.11), [objc4](https://github.com/apple-oss-distributions/objc4/tree/objc4-951.7): the macros they use
- [Clang](https://github.com/llvm/llvm-project): its predefined macros

**Details:**

`TargetConditionals.h` defines the macros that tell code for which system and CPU it is built  
(`TARGET_OS_OSX`, `TARGET_CPU_ARM64`, ...). Own text (0BSD): CarbonHeaders-18.1 has an old `TargetConditionals.h`  
without the macros of the current systems, and the one of CF is for Linux.
- The names: `CarbonHeaders/TargetConditionals.h` (`TARGET_CPU_*`, `TARGET_RT_*`, `TARGET_OS_MAC`, ...) and the macros that  
  open source projects use (`TARGET_OS_OSX`, `TARGET_OS_IOS`, `TARGET_OS_SIMULATOR`, `TARGET_OS_MACCATALYST`, `TARGET_OS_XR`,  
  `TARGET_OS_DRIVERKIT`, `TARGET_OS_LINUX` in the projects above).
- The values: the compiler's predefined macros (the CPU from `__x86_64__`, `__arm64__`, ...;  
  the header of the macOS SDKs describes macOS only).

- The values of the `TARGET_OS_*` macros on the other platforms: Clang's  
  [`TargetOSMacros.def`](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.6/clang/include/clang/Basic/TargetOSMacros.def#L33-L54)  
  (`TARGET_OS_IPHONE` 1 and `TARGET_OS_IOS` 0 on tvOS, watchOS and visionOS, `TARGET_OS_VISION` 1 on visionOS,  
  `TARGET_OS_EMBEDDED` 1 on devices and 0 on simulators).

**Chosen by the generator:** `TARGET_OS_XR` 1 on visionOS: that file does not have the macro.

**Not in the Open SDK:** a macro that no open source file names.

---

### `architecture/arm64/fenv.h`

**Files:**

- `data/headers/usr/include/architecture/arm64/fenv.h`

**Sources:**

- apple-oss [Libm](https://github.com/apple-oss-distributions/Libm/tree/Libm-2026) [`Source/ARM/fenv.h`](https://github.com/apple-oss-distributions/Libm/blob/Libm-2026/Source/ARM/fenv.h)
- the Arm Architecture Reference Manual
- [xnu](https://github.com/apple-oss-distributions/xnu/tree/xnu-12377.121.6) [`osfmk/mach/arm/_structs.h`](https://github.com/apple-oss-distributions/xnu/blob/xnu-12377.121.6/osfmk/mach/arm/_structs.h)

**Details:**

The floating-point environment of arm64 (`fenv_t`, `FE_TONEAREST`, ... for `fegetenv` and the like):
- The constants, `fexcept_t` and the size of `fenv_t`: `Libm/Source/ARM/fenv.h`.
- The bit positions of FPSR and FPCR: the Arm Architecture Reference Manual.
- The field names `__fpsr` and `__fpcr`: `xnu/osfmk/mach/arm/_structs.h` (`struct __darwin_arm_neon_state64`).

---

### `libDER/DERItem.h`, `libDER/libDER_config.h`

**Files:**

- `lib/frameworks.sh`
- `data/headers/usr/include/libDER/DERItem.h` (the own file for the releases before 26.5)

**Source:**

- [xnu](https://github.com/apple-oss-distributions/xnu/tree/xnu-12377.121.6): [`EXTERNAL_HEADERS/libDER/`](https://github.com/apple-oss-distributions/xnu/tree/xnu-12377.121.6/EXTERNAL_HEADERS/libDER) (APSL 2.0)

**Details:**

`oids.h` of apple-oss Security needs them.  
They are copied unchanged from `xnu/EXTERNAL_HEADERS/libDER/` where xnu has them (macOS 26.5).  
For the earlier releases `data/headers/usr/include/libDER/DERItem.h` is an own file with the same typedefs and struct  
(its comment names the xnu header).

---

### `os/log.h`

**Files:**

- `data/headers/usr/include/os/log.h`
- `data/symbols/libsystem-extra.txt`

**Sources:**

- [LLVM](https://github.com/llvm/llvm-project/tree/llvmorg-23.1.6) 23.1.6: [`clang/include/clang/Basic/Builtins.td`](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.6/clang/include/clang/Basic/Builtins.td) (Apache-2.0 with LLVM exception)
- [swift-5.2.5-RELEASE](https://github.com/swiftlang/swift/tree/swift-5.2.5-RELEASE): [`stdlib/public/Darwin/os/`](https://github.com/swiftlang/swift/tree/swift-5.2.5-RELEASE/stdlib/public/Darwin/os) (Apache-2.0 with Runtime Library Exception)
- [xnu](https://github.com/apple-oss-distributions/xnu/tree/xnu-12377.121.6): [`libkern/os/log.h`](https://github.com/apple-oss-distributions/xnu/blob/xnu-12377.121.6/libkern/os/log.h), [`config/Libkern.exports`](https://github.com/apple-oss-distributions/xnu/blob/xnu-12377.121.6/config/Libkern.exports)
- [configd](https://github.com/apple-oss-distributions/configd/tree/configd-1405.120.5): [`SystemConfiguration.fproj/SCD.c`](https://github.com/apple-oss-distributions/configd/blob/configd-1405.120.5/SystemConfiguration.fproj/SCD.c)
- configd of macOS 10.14 and 10.15: [configd-963.270.3](https://github.com/apple-oss-distributions/configd/tree/configd-963.270.3), [`SystemConfiguration.fproj/SCPrivate.h`](https://github.com/apple-oss-distributions/configd/blob/configd-963.270.3/SystemConfiguration.fproj/SCPrivate.h); [configd-1061.141.1](https://github.com/apple-oss-distributions/configd/tree/configd-1061.141.1), [`SystemConfiguration.fproj/SCD.c`](https://github.com/apple-oss-distributions/configd/blob/configd-1061.141.1/SystemConfiguration.fproj/SCD.c)
- apple-oss [Security](https://github.com/apple-oss-distributions/Security/tree/Security-58286.270.3.0.1) of macOS 10.14: [`OSX/utilities/src/debugging.c`](https://github.com/apple-oss-distributions/Security/blob/Security-58286.270.3.0.1/OSX/utilities/src/debugging.c)
- [Libsystem](https://github.com/apple-oss-distributions/Libsystem/tree/Libsystem-1356): [`init.c`](https://github.com/apple-oss-distributions/Libsystem/blob/Libsystem-1356/init.c)
- Apple's online documentation: [`os_log_create`](https://developer.apple.com/documentation/os/os_log_create) (macOS 10.12), [`os_log_info_enabled`](https://developer.apple.com/documentation/os/os_log_info_enabled), [`os_log_debug_enabled`](https://developer.apple.com/documentation/os/os_log_debug_enabled), [`OSLog.signpostsEnabled`](https://developer.apple.com/documentation/os/oslog/signpostsenabled) (macOS 10.14): the release that has `os/log.h` and `os/signpost.h`
- the xnu and syslog tags of the releases before macOS 11 (`libkern/os/log.h`, `libkern/os/trace.h`, `syslog/libsystem_asl.tproj/src/asl.c`): the release that has `os/log.h`, `os/trace.h` and `os/activity.h` ([Headers of the Open SDK](#headers-of-the-open-sdk))

**Details:**

`os_log` is the logging interface of macOS (`os_log(OS_LOG_DEFAULT, "...")`); programs write messages to the system log with it.  
Own text (0BSD). The format string is an ordinary C string literal; no section name of Apple's is used.
- The builtins `__builtin_os_log_format` and `__builtin_os_log_format_buffer_size`: LLVM's `Builtins.td`.
- The call `_os_log_impl(dso, log, type, format, buffer, length)`: swift-5.2.5-RELEASE `stdlib/public/Darwin/os/os.m`  
  (`_swift_os_log`), and the type of `length` (`uint32_t`) from `ob_len` of `os_trace_blob.h` in the same directory.
- `os_log_t`, `os_log_create(const char *subsystem, const char *category)`, the values of `OS_LOG_TYPE_DEFAULT` 0x00,  
  `INFO` 0x01, `DEBUG` 0x02, `ERROR` 0x10, `FAULT` 0x11 (type `uint8_t`), `OS_LOG_DEFAULT` as the object `_os_log_default`,  
  `OS_LOG_DISABLED` as `NULL`, `__dso_handle`: xnu `libkern/os/log.h` (kernel copy, APSL 2.0; only these facts, no text).
- The exports `__os_log_default`, `_os_log_create`: xnu `config/Libkern.exports`.
- `os_log_type_enabled(log, type)` and its use: configd `SCD.c` (line 590).
- `os_log_info_enabled(log)` and `os_log_debug_enabled(log)`: Apple's online documentation declares both as macros that tell whether  
  messages of that level are enabled. It shows neither the text of the macros nor their first release. Chosen by the generator:  
  they call `os_log_type_enabled` with `OS_LOG_TYPE_INFO` or `OS_LOG_TYPE_DEBUG`, and are in every `os/log.h` of the Open SDK.
- The symbols of the stub from macOS 10.14 on, where the header is installed: configd calls `os_log_type_enabled` (macOS 10.14:  
  `SCPrivate.h`, macOS 10.15: `SCD.c`), Security `debugging.c` of macOS 10.14 names it and `_os_log_impl` (`weak_log_f`),  
  and Swift `os.m` calls `_os_log_impl` (macOS 10.15 too).
- That the symbols are in libSystem: `libsystem_trace.dylib` is part of it, `Libsystem/init.c` (`_libtrace_init`).

**Not in the Open SDK:** `os/log.h` for macOS 10.12 and 10.13: no source of these releases names `_os_log_impl` and  
`os_log_type_enabled`, which its macros need, so the stub would lack them.

**Checks:** whether the result runs (messages with the right type and arguments in `log show`) was tested on macOS;  
that is a test result, not a source.

---

### `os/signpost.h`, `os/activity.h`, `os/trace.h`

**Files:**

- `data/headers/usr/include/os/` (`signpost.h`, `activity.h`, `trace.h`)

**Sources:**

- [swift-5.2.5-RELEASE](https://github.com/swiftlang/swift/tree/swift-5.2.5-RELEASE): [`stdlib/public/SwiftShims/OSOverlayShims.h`](https://github.com/swiftlang/swift/blob/swift-5.2.5-RELEASE/stdlib/public/SwiftShims/OSOverlayShims.h), [`stdlib/public/Darwin/os/os_signpost.swift`](https://github.com/swiftlang/swift/blob/swift-5.2.5-RELEASE/stdlib/public/Darwin/os/os_signpost.swift)
- apple-oss [Security](https://github.com/apple-oss-distributions/Security/tree/Security-61901.120.67): files that call these interfaces (APSL 2.0)
- [xnu](https://github.com/apple-oss-distributions/xnu/tree/xnu-12377.121.6): [`libkern/os/trace.h`](https://github.com/apple-oss-distributions/xnu/blob/xnu-12377.121.6/libkern/os/trace.h) (APSL 2.0)

**Details:**

Interfaces for tracing (signposts mark intervals for Instruments, activities group log messages).  
The headers are no-op stand-ins, nothing crosses into the system: no symbol is imported, no value reaches a system function,  
nothing is traced. Own text (0BSD).
- Names and values that a public source states: `OS_SIGNPOST_ID_NULL`, `OS_SIGNPOST_ID_INVALID`, `OS_SIGNPOST_ID_EXCLUSIVE`  
  (`0xEEEEB0B5B2B2EEEE`), `OS_LOG_CATEGORY_POINTS_OF_INTEREST` and the 64-bit type of `os_signpost_id_t`: `OSOverlayShims.h`.
- The names `OS_SIGNPOST_EVENT`, `OS_SIGNPOST_INTERVAL_BEGIN`, `OS_SIGNPOST_INTERVAL_END`, `os_signpost_enabled`,  
  `os_signpost_id_generate`, `os_signpost_id_make_with_pointer`: `os_signpost.swift`.
- The names and the form of the calls `os_signpost_event_emit`, `os_signpost_interval_begin/_end`, `os_signpost_emit_with_type`,  
  `OS_SIGNPOST_ENABLE_TELEMETRY`: Security (`keychain/SigninMetrics/OctagonSignPosts.h`, `OSX/utilities/SecDbStats.c`).
- The names and the form of the calls `os_activity_t`, `os_activity_create`, `OS_ACTIVITY_CURRENT`, `OS_ACTIVITY_FLAG_DEFAULT`,  
  `OS_ACTIVITY_FLAG_IF_NONE_PRESENT`, `os_activity_scope`, `os_activity_scope_enter/_leave`, `struct os_activity_scope_state_s`,  
  `os_activity_initiate`: Security (`OSX/sec/Security/SecTrust.c`, `SecLogging.c`, `OSX/include/security_keychain/SecItem.cpp`).
- The names and form of `os_trace`, `os_trace_info`, `os_trace_debug`, `os_trace_error`, `os_trace_fault`,  
  `os_trace_info_enabled`, `os_trace_debug_enabled`: xnu `libkern/os/trace.h` (names only).

**Chosen by the generator:** used only inside these headers: the numbers of `os_signpost_type_t` (1, 2, 3),  
the values of `os_activity_flag_t` (0 and 2), the size of `struct os_activity_scope_state_s`,  
the empty string of `OS_SIGNPOST_ENABLE_TELEMETRY`. `os_activity_create` returns `NULL`; the objects of the system are not made.

---

### `sysdir.h`

**Files:**

- `data/headers/usr/include/sysdir.h`
- `data/symbols/libsystem-extra.txt`

**Sources:**

- apple-oss [configd](https://github.com/apple-oss-distributions/configd/tree/configd-1405.120.5): [`configd.tproj/plugin_support.c`](https://github.com/apple-oss-distributions/configd/blob/configd-1405.120.5/configd.tproj/plugin_support.c), [`SystemConfiguration.fproj/SCNetworkInterface.c`](https://github.com/apple-oss-distributions/configd/blob/configd-1405.120.5/SystemConfiguration.fproj/SCNetworkInterface.c)
- apple-oss [system_cmds](https://github.com/apple-oss-distributions/system_cmds/tree/system_cmds-1039): [`arch/arch.c`](https://github.com/apple-oss-distributions/system_cmds/blob/system_cmds-1039/arch/arch.c)
- apple-oss [Libc-997.90.3](https://github.com/apple-oss-distributions/Libc/tree/Libc-997.90.3) of macOS 10.9: [`include/NSSystemDirectories.h`](https://github.com/apple-oss-distributions/Libc/blob/Libc-997.90.3/include/NSSystemDirectories.h)
- [swift-foundation](https://github.com/swiftlang/swift-foundation) c761f0f: [`FileManager+DarwinSearchPaths.swift`](https://github.com/swiftlang/swift-foundation/blob/c761f0f3785e7b7c36a58b2c6f0bd3e5df715938/Sources/FoundationEssentials/FileManager/SearchPaths/FileManager%2BDarwinSearchPaths.swift)
- [VirtualBox](https://github.com/VirtualBox/virtualbox) 417ba6a: [`RTPathUserDocuments-darwin.cpp`](https://github.com/VirtualBox/virtualbox/blob/417ba6a9e038/src/VBox/Runtime/r3/darwin/RTPathUserDocuments-darwin.cpp)
- [ObjFW](https://github.com/ObjFW/ObjFW) f83a731: [`src/OFSystemInfo.m`](https://github.com/ObjFW/ObjFW/blob/f83a7313d6ca/src/OFSystemInfo.m)
- [espra](https://github.com/espra/espra) 307e368: [`lib/sys/sys.zig`](https://github.com/espra/espra/blob/307e368eb7d3/lib/sys/sys.zig)
- [vengi](https://github.com/vengi-voxel/vengi) 32d1284: [`src/modules/io/system/Unix.cpp`](https://github.com/vengi-voxel/vengi/blob/32d12846d666/src/modules/io/system/Unix.cpp)
- [Pixel Composer](https://github.com/Ttanasart-pt/Pixel-Composer) 7ba5d31: [`filesystem.cpp`](https://github.com/Ttanasart-pt/Pixel-Composer/blob/7ba5d310abc0ecb411dd38576930b26eac4743c0/extensions/libfilesystem/libfilesystem/libfilesystem/filesystem.cpp)

**Details:**

The functions of `sysdir.h` list the standard directories of macOS (`~/Library/Caches`, `/Library`, ...). Own text (0BSD).
- The two functions and `sysdir_search_path_enumeration_state`: configd and `arch.c` call them.  
  `sysdir_search_path_directory_t` and `sysdir_search_path_domain_mask_t`: swift-foundation converts its values to these types.
- `SYSDIR_DIRECTORY_LIBRARY`, `SYSDIR_DOMAIN_MASK_LOCAL` and `SYSDIR_DOMAIN_MASK_SYSTEM`: configd. `SYSDIR_DOMAIN_MASK_ALL`: `arch.c`.
- `SYSDIR_DOMAIN_MASK_USER` and `SYSDIR_DIRECTORY_DOCUMENT`: VirtualBox. `SYSDIR_DIRECTORY_APPLICATION_SUPPORT`: ObjFW.  
  `SYSDIR_DIRECTORY_CACHES`: espra. `SYSDIR_DIRECTORY_DESKTOP`, `_DOWNLOADS`, `_PICTURES` and `_SHARED_PUBLIC`: vengi.  
  `SYSDIR_DIRECTORY_MOVIES` and `_MUSIC`: Pixel Composer.  
  These programs include Apple's header, so they are the source only for the spelling of the names.
- The values and the signatures are derived from `NSSystemDirectories.h`: `SYSDIR_DIRECTORY_CACHES` gets the value of `NSCachesDirectory`,  
  `SYSDIR_DOMAIN_MASK_USER` that of `NSUserDomainMask`, and so on. VirtualBox says that this interface "was renamed in 10.12 to sysdir",  
  and passes the corresponding constants to the old and the new functions.
- Chosen by the generator: `sysdir_search_path_domain_mask_t` is an integer type of 32 bits, as swift-foundation converts to it from  
  `UInt32`, so that C++ can combine the masks.
- macOS 10.12 and later: the same comment of VirtualBox, which calls the functions for a deployment target of 10.12 and later.

**Not in the Open SDK:** the names for the other directories of `NSSystemDirectories.h` (such as `NSUserDirectory`) and for `NSNetworkDomainMask`:  
no source for their `SYSDIR_*` names was found.

---

### `xpc/xpc.h` and its symbols

**Files:**

- `data/headers/usr/include/xpc/xpc.h`
- `data/symbols/libsystem-xpc.txt`
- `lib/stubs.sh` (`stubs_xpc`)

**Sources:**

- Apple's [XPC documentation](https://developer.apple.com/documentation/xpc)
- [WebKit](https://github.com/WebKit/WebKit/tree/4940531db2fa) 4940531 (Apple's own open source project):  
  [`Source/WTF/wtf/spi/darwin/XPCSPI.h`](https://github.com/WebKit/WebKit/blob/4940531db2fa/Source/WTF/wtf/spi/darwin/XPCSPI.h) (BSD-2-Clause; facts only, no text)
- [Libsystem](https://github.com/apple-oss-distributions/Libsystem/tree/Libsystem-1356): [`requiredlibs`](https://github.com/apple-oss-distributions/Libsystem/blob/Libsystem-1356/requiredlibs), [`xcodescripts/linker_arguments.sh`](https://github.com/apple-oss-distributions/Libsystem/blob/Libsystem-1356/xcodescripts/linker_arguments.sh)

**Details:**

XPC is the interface of macOS for messages between processes (`xpc_connection_create`, `xpc_dictionary_create`, ...).  
Own text (0BSD), full Open SDK only. Apple publishes no source code of libxpc. libSystem re-exports it, so its symbols are in `libSystem.B.tbd`:  
`Libsystem/requiredlibs` lists `xpc`, and `linker_arguments.sh` links each of them with `-Wl,-reexport-l<lib>`.
- The functions and variables, their parameters and the release that brought each one:  
  the documentation, the C declaration on the page of each name.  
  152 names from macOS 12.0 or earlier and 16 of sessions, listeners and rich errors (13.0 and 14.0), each has `API_AVAILABLE` with its release, and the stub of a release has the names up to that release (`data/symbols/libsystem-xpc.txt`).
- The object and block types, `XPC_GLOBAL_OBJECT`, `XPC_ARRAY_APPEND`, `XPC_CONNECTION_MACH_SERVICE_LISTENER` (`1 << 0`),  
  the order of the activity states and the 11 variables behind `XPC_TYPE_*`, `XPC_ERROR_*` and  
  `XPC_ERROR_KEY_DESCRIPTION`: WebKit's `XPCSPI.h`.
- Which functions return an object that the caller releases (`OS_OBJECT_RETURNS_RETAINED`): the names with create or copy,  
  and `xpc_connection_send_message_with_reply_sync`, whose page says so.

#### Sessions, listeners and rich errors (macOS 13.0 and 14.0)

- The Objective-C pages of the documentation (fetched 2026-11-27) give the C declarations and the releases.
- The types of the blocks and the types `xpc_session_t` (`OS_xpc_session`) and `xpc_listener_t` (`OS_xpc_listener`):  
  the Swift pages of the same names.
- The `create` functions return a retained object (their pages say to call `xpc_release`); the other results are not annotated  
  (a result that the caller releases but the header does not say leaks under ARC; the opposite crashes).
- `xpc_rich_error_can_retry` and `xpc_rich_error_copy_description` have no release on their pages.
- The flags: the pages name `none`, `inactive`, `privileged` (session) and `none`, `inactive` (listener) in Swift and  
  `XPC_SESSION_CREATE_INACTIVE`, `XPC_LISTENER_CREATE_INACTIVE` in the text, but give no value, no C type and no other C name.  
  The open projects that name values (rama, objc2, pyobjc) take them from Apple's headers, so they are no source.

**Not in the Open SDK (no public value):**
- `XPC_TYPE_*` of the other types (the documentation names the macros, not their variables),  
  `XPC_BOOL_TRUE`/`FALSE`, `XPC_CONNECTION_MACH_SERVICE_PRIVILEGED`, `XPC_EVENT_KEY_NAME`.
- The flags of sessions and listeners (see above).
- The functions of macOS 14.4 and later (peer requirements; the full Open SDK of 14.3 must not have them).
- `XPC_TYPE_SESSION`, `XPC_TYPE_LISTENER`, `XPC_TYPE_RICH_ERROR` (no public variable behind them).

**Chosen by the generator:**
- the release 14.0 of `xpc_rich_error_can_retry` and `xpc_rich_error_copy_description` (their pages give none): that of  
  `XPC_TYPE_RICH_ERROR` (the sessions of 13.0 return rich errors, so 13.0 is possible);
- the types `xpc_session_create_flags_t` and `xpc_listener_create_flags_t` are `uint64_t`,  
  wide enough for any enumeration, so that a call with 0 or any value of the real type passes it correctly.

**Checks:** `data/symbols/libsystem-xpc.txt` names the source and release of every symbol; the step stubs stops if the declarations  
of the header differ from the list.

---

### C headers of the scans

**Files:**

- `helpers/clang_scan.py`

**Sources:**

- ISO C99 (7.15, 7.16, 5.2.4.2.2)
- C11 (5.2.4.2.2)
- [Clang](https://github.com/llvm/llvm-project)'s builtins and predefined macros

**Details:**

The symbol scans (`header_syms.py`, `libsystem_syms.py`) need `stdbool.h`, `stdarg.h` and `float.h`.  
The Open SDK does not contain them, the compiler provides them;  
the `clang` of FreeBSD and OpenBSD does not (the system's own headers are in `/usr/include`).  
Only a header that is missing is supplied, in a temporary directory that is not part of the Open SDK.
- `stdbool.h`: ISO C99 7.16.
- `stdarg.h`: ISO C99 7.15, with the `__builtin_va_*` functions of Clang.
- `float.h`: ISO C99 and C11 5.2.4.2.2, with the macros that Clang predefines (`__DBL_MAX__` and so on).

---

### `CoreFoundation.modulemap`, `CFCompat.h.in`

**Files:**

- `data/headers/System/Library/Frameworks/CoreFoundation.framework/Versions/A/Modules/module.modulemap`
- `data/CFCompat.h.in`

**Sources:**

- [swift-corelibs-foundation](https://github.com/swiftlang/swift-corelibs-foundation/tree/swift-6.0-RELEASE), tag swift-6.0-RELEASE: [`Sources/CoreFoundation/include/CFBase.h`](https://github.com/swiftlang/swift-corelibs-foundation/blob/swift-6.0-RELEASE/Sources/CoreFoundation/include/CFBase.h), [`CFAvailability.h`](https://github.com/swiftlang/swift-corelibs-foundation/blob/swift-6.0-RELEASE/Sources/CoreFoundation/include/CFAvailability.h) (Apache 2.0)
- [AvailabilityVersions](https://github.com/apple-oss-distributions/AvailabilityVersions/tree/AvailabilityVersions-157.2): [`Availability.h`](https://github.com/apple-oss-distributions/AvailabilityVersions/blob/AvailabilityVersions-157.2/templates/Availability.h)
- apple-oss [CF-1153.18](https://github.com/apple-oss-distributions/CF/tree/CF-1153.18): [`CFAvailability.h`](https://github.com/apple-oss-distributions/CF/blob/CF-1153.18/CFAvailability.h) (APSL 2.0)
- the apple-oss projects [DiskArbitration](https://github.com/apple-oss-distributions/DiskArbitration/tree/DiskArbitration-535.120.1.0.1), [configd](https://github.com/apple-oss-distributions/configd/tree/configd-1405.120.5) ([`SystemConfiguration.fproj`](https://github.com/apple-oss-distributions/configd/tree/configd-1405.120.5/SystemConfiguration.fproj)), [Security](https://github.com/apple-oss-distributions/Security/tree/Security-61901.120.67): the macros their headers use
- [Clang's documentation](https://clang.llvm.org/docs/Modules.html#module-map-language): "Module Map Language"

**Details:**

- `CFCompat.h.in` is appended to `CFAvailability.h` of apple-oss CF (APSL 2.0): the macros that the headers of  
  DiskArbitration, SystemConfiguration and Security use, but the older `CFAvailability.h` does not define.
  - Which macros: the headers of these projects, which use them.
  - Their definitions (`CF_ASSUME_NONNULL_*`, `CF_BRIDGED_TYPE`, `CF_IMPLICIT_BRIDGING_*`, `CF_SWIFT_NAME`, `CF_SWIFT_UNAVAILABLE`,  
    `CF_CLOSED_ENUM`, `CF_STRING_ENUM` and `CF_EXTENSIBLE_STRING_ENUM` (`swift_wrapper`), `CF_ENUM` and `CF_OPTIONS`  
    with one argument): swift-corelibs-foundation's `CFBase.h` and `CFAvailability.h`.
  - `CF_AVAILABLE` and the like through `__OSX_AVAILABLE_STARTING`: `Availability.h` of AvailabilityVersions.
- `module.modulemap` lets Clang and Swift import CoreFoundation as a module: own text (0BSD),  
  a framework module as Clang's documentation of modules describes it.

---

### Newer CoreFoundation declarations and symbols

**Files:**

- `data/CF/`
- `helpers/apply_diff.py`
- `data/symbols/doc/CoreFoundation.txt`
- `tools/doc_symbols.py`
- `data/licenses/swift-corelibs-foundation-LICENSE.txt`
- `lib/frameworks.sh`

**Sources:**

- [swift-corelibs-foundation](https://github.com/swiftlang/swift-corelibs-foundation/tree/swift-6.4.3-RELEASE), tag swift-6.4.3-RELEASE (8ddfb630bbb5):  
  [`Sources/CoreFoundation/include`](https://github.com/swiftlang/swift-corelibs-foundation/tree/swift-6.4.3-RELEASE/Sources/CoreFoundation/include) (Apache 2.0 with Runtime Library Exception)
- [Apple's documentation of Core Foundation](https://developer.apple.com/documentation/corefoundation) (fetched 2026-11-26 and 2026-11-27)
- apple-oss [CF-1153.18](https://github.com/apple-oss-distributions/CF/tree/CF-1153.18) (`data/manifests/`): headers, [`CFSocketStream.c`](https://github.com/apple-oss-distributions/CF/blob/CF-1153.18/CFSocketStream.c)
- [xnu](https://github.com/apple-oss-distributions/xnu/tree/xnu-12377.121.6): [`osfmk/mach/machine.h`](https://github.com/apple-oss-distributions/xnu/blob/xnu-12377.121.6/osfmk/mach/machine.h)

**Details:**

The base is CF-1153.18, which has none of the APIs that came after 2018 (`CFDateFormatterCreateISO8601Formatter`, for example).  
The newer declarations come from swift-corelibs-foundation; Apple's documentation decides which of them are taken over.

#### Newer declarations

Each file that has text of swift-corelibs-foundation carries a `Modified by osxcross-open-sdk` line that names the source.
- `data/CF/CFNotificationCenter.h` and `data/CF/CFAttributedString.h`: the headers of that project, with the  
  includes written as in a framework (`<CoreFoundation/...>`); `CFNotificationCenterGetDistributedCenter` is  
  declared for `TARGET_OS_OSX` only (the project's `TARGET_OS_OSX || TARGET_OS_WIN32` is for its Windows port).  
  `CoreFoundation.h` includes both.
- `data/CF/additions.patch` (a unified diff of the CF-1153.18 headers, applied by `helpers/apply_diff.py`):  
  in `CFBase.h` the version numbers of 10.10 and 10.11, in `CFBundle.h` `CFBundleIsExecutableLoadable`,  
  `CFBundleIsExecutableLoadableForURL`, `CFBundleIsArchitectureLoadable` and `kCFBundleExecutableArchitectureARM64`,  
  in `CFDateFormatter.h` `CFISO8601DateFormatOptions` and `CFDateFormatterCreateISO8601Formatter`, in `CFError.h`  
  `kCFErrorLocalizedFailureKey`, in `CFNumberFormatter.h` the four styles of 10.11, in `CFURL.h` the resource keys  
  of 10.11 to 11.3 and two bookmark options, in `CFUserNotification.h` the two keys that CF-1153.18 declares  
  only for iOS.

#### Typed declarations

`data/CF/typed.patch` (applied after `additions.patch`): the typed declarations of the project's headers that Apple's  
documentation shows as well (the Swift declarations of its pages give the type names and the optionality  
of every parameter and result):
- the aliases `CFLocaleIdentifier`, `CFLocaleKey`, `CFCalendarIdentifier`, `CFRunLoopMode`, `CFErrorDomain`,  
  `CFDateFormatterKey`, `CFNumberFormatterKey` and `CFStreamPropertyKey` (`CF_STRING_ENUM` or  
  `CF_EXTENSIBLE_STRING_ENUM`) and `CFNotificationName` (in `CFLocale.h` and `CFTimeZone.h`) in the places  
  where the project uses them; the pages of the constants are members of the alias pages (`cflocalekey/...`);
- `CFRunLoopRunResult` as the result of `CFRunLoopRunInMode`;
- the enumerations with a type but no name (`CF_ENUM(CFOptionFlags) {`) of `CFCalendar.h`, `CFMessagePort.h`,  
  `CFPropertyList.h`, `CFSocket.h` and `CFUserNotification.h` (the pages type their constants `CFOptionFlags`,  
  `Int32` and `CFIndex`);
- `CF_ASSUME_NONNULL_BEGIN/END` and `_Nullable` in `CFPreferences.h`, `_Null_unspecified` in `CFStream.h`  
  (the pages show `?` and `!`; the other headers have no annotation in the project).

#### What was taken over

Apple's documentation decides: a declaration of the project's header that it lists for macOS  
(the page of each name is in the documentation's JSON; the page names the module "Core Foundation" and macOS).  
The release in each `API_AVAILABLE(macos(...))` is the `introducedAt` of that page (the project writes `10.16` for `11.0`).

#### Values

Every enumerator and constant that both CF-1153.18 and the project's headers have  
is the same (compared with Clang's AST of both header sets: no difference). The documentation's pages give names, kinds and  
releases but no values, so the values of the added enumerators have the project as their only source;  
one of them can be checked in open code: `kCFBundleExecutableArchitectureARM64` is `CPU_TYPE_ARM64` (xnu `osfmk/mach/machine.h`).

#### Symbols of `CoreFoundation.tbd`

- The symbols of `CoreFoundation.tbd` come from the headers as before. `data/symbols/doc/CoreFoundation.txt` adds  
  the C functions and global data that the documentation lists for macOS and that no header of the Open SDK names  
  (made by `tools/doc_symbols.py --headers <Headers of a built Open SDK> CoreFoundation`; the list says  
  which day the pages were fetched, and the release of each name, which the generator applies:  
  the Open SDK of 14.3 has none of 15.0 or later). Functions that headers define inline (`CFSwapInt32`, ...) and  
  `kCFNotFound` are in the documentation too and are not exported; the headers name them, so the list leaves them out.
- The stream constants (`kCFStreamPropertySOCKSProxy`, `kCFStreamSocketSecurityLevel...`, `kCFStreamErrorDomainSSL`, ...)  
  are in the list although no header of the Open SDK declares them: the documentation names the module "Core Foundation",  
  and CF-1153.18's own `CFSocketStream.c` defines them (`CONST_STRING_DECL`).
- `CoreFoundation.tbd`'s `current-version` stays 1153.18 (the version of the source of the library, not of the headers).

#### Not in the Open SDK

- Nothing else of the project's headers: `CF_NOESCAPE`, `CF_BRIDGED_MUTABLE_TYPE`, the types of `CFLog` and `CFUniChar`,  
  and everything that the documentation does not list (`CFDateComponents`, `CFDateInterval`, `CFRunArray`,  
  `CFLogUtilities.h`, `kCFLocaleTemperatureUnitKey`, the private headers, `CFStream.h`'s SOCKS names).
- What is written for the Swift runtime or other systems: `Boolean` as `bool`, `kCFNotFound` as a `static const`  
  (CF-1153.18 and Apple's have an enumerator), `TARGET_OS_WASI`, `TARGET_OS_BSD`, `TARGET_OS_WIN32`,  
  `DEPLOYMENT_RUNTIME_SWIFT`, `CF_SWIFT_*`, `_CF*` functions of `ForSwiftFoundationOnly.h`, `CF_PRIVATE`.

---

### `CoreServices/FSEvents.h` and its symbols

**Files:**

- `data/headers/System/Library/Frameworks/CoreServices.framework/Versions/A/Headers/`
- `data/symbols/CoreServices-fsevents.txt`
- `lib/frameworks.sh`

**Sources:**

- Apple's documentation of [File System Events](https://developer.apple.com/documentation/coreservices/file_system_events)  
  and of the module [Core Services](https://developer.apple.com/documentation/coreservices)
- fsevent-sys ([octplane/fsevent-rust](https://github.com/octplane/fsevent-rust/tree/8a5d1684e0c423efdc2ebf7ec50b4c56143a3441) 8a5d168): [`fsevent-sys/src/fsevent.rs`](https://github.com/octplane/fsevent-rust/blob/8a5d1684e0c423efdc2ebf7ec50b4c56143a3441/fsevent-sys/src/fsevent.rs) (MIT)
- [dotnet/macios](https://github.com/dotnet/macios/tree/908ef972fc3fc5e822839a9d97643e43bfa5574f) 908ef97: [`src/CoreServices/FSEvents.cs`](https://github.com/dotnet/macios/blob/908ef972fc3fc5e822839a9d97643e43bfa5574f/src/CoreServices/FSEvents.cs) (MIT; written by hand, author and copyright in its head; facts only, the C names of the flags are not there)
- [libuv](https://github.com/libuv/libuv/tree/de4c8602d54255c4e7f3fa91dd6f44b682679724) de4c860: [`src/unix/darwin-stub.h`](https://github.com/libuv/libuv/blob/de4c8602d54255c4e7f3fa91dd6f44b682679724/src/unix/darwin-stub.h) (MIT)
- [`git`](https://github.com/git/git/tree/acba8bf9753134d9bde89f94369f775838a8c5fe) acba8bf: [`compat/fsmonitor/fsm-listen-darwin.c`](https://github.com/git/git/blob/acba8bf9753134d9bde89f94369f775838a8c5fe/compat/fsmonitor/fsm-listen-darwin.c), [`config.mak.uname`](https://github.com/git/git/blob/acba8bf9753134d9bde89f94369f775838a8c5fe/config.mak.uname)
- [`fswatch`](https://github.com/emcrisostomo/fswatch/tree/40dfff9) 40dfff9: [`libfswatch/CMakeLists.txt`](https://github.com/emcrisostomo/fswatch/blob/40dfff9/libfswatch/CMakeLists.txt), [`fsevents_monitor.cpp`](https://github.com/emcrisostomo/fswatch/blob/40dfff9/libfswatch/src/libfswatch/c++/fsevents_monitor.cpp)
- Go [`fsnotify/fsevents`](https://github.com/fsnotify/fsevents/tree/v0.2.0) v0.2.0 (f73112e): [`wrap.go`](https://github.com/fsnotify/fsevents/blob/v0.2.0/wrap.go)
- ld64 of [cctools-port](https://github.com/tpoechtrager/cctools-port/tree/ef969083aecf77dee1814d6961a06b88af23edef) ef96908: [`cctools/ld64/src/ld/Options.cpp`](https://github.com/tpoechtrager/cctools-port/blob/ef969083aecf77dee1814d6961a06b88af23edef/cctools/ld64/src/ld/Options.cpp) (`Options::findFile`)

**Details:**

FSEvents tells a program which files and directories changed (`FSEventStreamCreate`, ...); `git`, `fswatch` and file watchers use it.  
Own text (0BSD), full Open SDK only. Apple publishes no source code of CoreServices. `CoreServices.h` includes only `FSEvents.h`.
- The functions, types, the fields of `FSEventStreamContext`, the constants and the release that brought each one:  
  the documentation of File System Events, the C declaration on the page of each name. It shows the flags and  
  `kFSEventStreamEventIdSinceNow` as enumerators and the keys of the extended data as macros, so the 22 functions are the only symbols.
- The values of the flags and of `kFSEventStreamEventIdSinceNow`, the order of the fields of `FSEventStreamContext`,  
  and `kFSEventStreamCreateFlagUseExtendedData`, `kFSEventStreamCreateFlagFullHistory` and `kFSEventStreamEventFlagItemCloned`,  
  which the documentation does not list: fsevent-sys. The same values, and the strings of  
  `kFSEventStreamEventExtendedDataPathKey` (`"path"`) and `kFSEventStreamEventExtendedFileIDKey` (`"fileID"`): dotnet/macios.  
  Part of the values are also in libuv; `kFSEventStreamEventFlagItemCloned` also in `git`.
- The other symbols of the stub: the module Core Services of Apple's documentation, as for the other stubs  
  (made by `tools/doc_symbols.py`, see [Link stubs](#link-stubs-from-apples-documentation); the page of each symbol is in its line of `data/symbols/doc/CoreServices.txt`).
- The stub re-exports `CoreFoundation` (`reexported-libraries`, install name from `data/libraries.txt`);  
  ld64 looks it up at that path (`Options::findFile`), so `CoreFoundation.framework/Versions/A/CoreFoundation.tbd` is the file,  
  see [framework layout](#framework-layout-and-cocoaframework).
- Why CoreServices re-exports CoreFoundation: open projects link only `-framework CoreServices` (`git`: `config.mak.uname`;  
  `fswatch`: `libfswatch/CMakeLists.txt`; `fsnotify/fsevents`: `wrap.go`) and call CF functions  
  (`CFStringCreateWithCString` and `CFArrayCreate` in `fsm-listen-darwin.c`, `CFRunLoopGetCurrent` in `fsevents_monitor.cpp`,  
  `CFArrayCreateMutable` in `wrap.go`), so they rely on it (default branches as of 2026-11-26).

**Not in the Open SDK:**
- The flags `WithDocId` and `DeviceState` of dotnet/macios: no C name in these sources.
- `kFSEventStreamEventExtendedDocIDKey`: the documentation lists it for macOS 14.0 and dotnet/macios gives `"docID"`,  
  but it is not taken over yet.

**Checks:** `data/symbols/CoreServices-fsevents.txt` names the source and release of every symbol; the step frameworks stops  
if the declarations of the header differ from the list.

---

### The headers of `CoreGraphics`

**Files:**

- `data/headers/System/Library/Frameworks/CoreGraphics.framework/Versions/A/Headers/`
- `data/symbols/doc/CoreGraphics.txt`
- `lib/frameworks.sh`

**Sources:**

- Apple's documentation: the pages of the types, macros, constants and functions in [Core Graphics](https://developer.apple.com/documentation/coregraphics)  
  and [Core Foundation](https://developer.apple.com/documentation/corefoundation) (fetched 2026-11-26 and 2026-11-27, those of the affine transforms 2026-12-24),  
  and [Using Imported C Structs and Unions in Swift](https://developer.apple.com/documentation/swift/using-imported-c-structs-and-unions-in-swift)
- [swift-corelibs-foundation](https://github.com/swiftlang/swift-corelibs-foundation/tree/8ddfb630bbb581f71fba5960a821dbbd9215a70e) 8ddfb63 (tag swift-6.4.3-RELEASE): [`Sources/Foundation/NSGeometry.swift`](https://github.com/swiftlang/swift-corelibs-foundation/blob/8ddfb630bbb581f71fba5960a821dbbd9215a70e/Sources/Foundation/NSGeometry.swift), [`CGFloat.swift`](https://github.com/swiftlang/swift-corelibs-foundation/blob/8ddfb630bbb581f71fba5960a821dbbd9215a70e/Sources/Foundation/CGFloat.swift) (Apache 2.0)
- [Swift](https://github.com/swiftlang/swift/tree/9b963b7c464d06a1bf5aef3aca78c910c0945744) 9b963b7: [`stdlib/public/Darwin/CoreGraphics/CoreGraphics.swift`](https://github.com/swiftlang/swift/blob/9b963b7c464d06a1bf5aef3aca78c910c0945744/stdlib/public/Darwin/CoreGraphics/CoreGraphics.swift),  
  and 6228f66: [`lib/ClangImporter/SwiftDeclSynthesizer.cpp`](https://github.com/swiftlang/swift/blob/6228f6664b2322eb531f7f50b416650618600585/lib/ClangImporter/SwiftDeclSynthesizer.cpp) (Apache 2.0)
- GNUstep: [libs-opal](https://github.com/gnustep/libs-opal/tree/c4502a181068512fdc1c918b953ba172ec0a8979) c4502a1: [`Headers/CoreGraphics/CGBase.h`](https://github.com/gnustep/libs-opal/blob/c4502a181068512fdc1c918b953ba172ec0a8979/Headers/CoreGraphics/CGBase.h), [`CGAffineTransform.h`](https://github.com/gnustep/libs-opal/blob/c4502a181068512fdc1c918b953ba172ec0a8979/Headers/CoreGraphics/CGAffineTransform.h), [`CoreGraphics.h`](https://github.com/gnustep/libs-opal/blob/c4502a181068512fdc1c918b953ba172ec0a8979/Headers/CoreGraphics/CoreGraphics.h) (LGPL; names, values and the order of fields only)

**Details:**

The types for points, sizes, vectors and rectangles, the functions on them (`CGRectMake`, `CGRectGetMinX`, ...),  
and the affine transforms that move, scale and rotate them (`CGAffineTransformMakeScale`, `CGRectApplyAffineTransform`, ...).  
Many other frameworks use them in their functions, so programs need them also when they draw nothing.  
Own text (0BSD), full Open SDK only. Apple publishes no source code of CoreGraphics.
- `CoreGraphics.h` includes only `CGBase.h`, `CGGeometry.h` and `CGAffineTransform.h`. libs-opal has headers with these names,  
  and its `CoreGraphics.h` includes the three.
- `CGFloat` is a `double` on 64-bit CPUs and a `float` on 32-bit CPUs: the documentation and `CGFloat.swift`.
- `CGFLOAT_TYPE`, `CGFLOAT_IS_DOUBLE`, `CGFLOAT_DEFINED`, `CGFLOAT_MIN` and `CGFLOAT_MAX`: the names and the numbers of `CGFLOAT_MIN` and  
  `CGFLOAT_MAX` are in the documentation (those of `DBL_MIN`, `DBL_MAX`, `FLT_MIN` and `FLT_MAX`), the other values in libs-opal.
- The names and types of the fields of `CGPoint`, `CGSize`, `CGVector`, `CGRect`, `CGAffineTransform` and `CGAffineTransformComponents`:  
  the documentation, the page of each field.
- The order of the fields: the documentation lists the initializer that Swift makes for an imported C struct,  
  `init(dx:dy:)` of `CGVector` for example. It has the fields in the order of the struct (`SwiftDeclSynthesizer.cpp`).  
  `NSGeometry.swift` has the same order for `CGPoint`, `CGSize` and `CGRect`, `CoreGraphics.swift` for `CGVector`,  
  and libs-opal for `CGAffineTransform`. For `CGAffineTransformComponents` the documentation is the only source.
- `CGRectEdge`: the names and the type `uint32_t` are in the documentation, the values 0 to 3 in `NSGeometry.swift`.
- The constants, the functions and the release that brought each one: the documentation, the C declaration on the page of each name.  
  It shows `CGPointMake`, `CGSizeMake`, `CGVectorMake` and `CGRectMake` as `static`, so they are inline functions and no symbols.

**Not in the Open SDK:**
- Everything else of CoreGraphics (`CGContext`, `CGColor`, `CGPath`, ...). No public source covers what Apple's `CoreGraphics.h` includes.
- `CGFLOAT_EPSILON` and `CGVECTOR_DEFINED`: the documentation names them without a value.
- `CG_EXTERN`, `CG_INLINE` and similar macros: the documentation names them without a definition. The headers use those of CoreFoundation.
- The macros `CGAffineTransformMake`, `CGPointApplyAffineTransform`, `CGPointEqualToPoint`, ...: the documentation names them  
  besides the functions of the same names, without a definition.

**Checks:** the step frameworks stops if the headers declare a symbol that is not in the stub. A unit test compares the releases  
in `CGGeometry.h` and `CGAffineTransform.h` with those in `data/symbols/doc/CoreGraphics.txt`.

---

### Security names of macOS 27.0

**Files:**

- `data/symbols/doc/Security.txt`
- `lib/frameworks.sh` (`fw_tbd`)

**Sources:**

- Apple's [documentation of Security](https://developer.apple.com/documentation/security) (fetched 2026-11-27)
- apple-oss [Security-61901.120.67](https://github.com/apple-oss-distributions/Security/tree/Security-61901.120.67) (the open source release of macOS 26.5)

**Details:**

- The names that the documentation lists for Security and that Security-61901.120.67 lacks:  
  four variables (`kSecCFErrorDetachedCertificates`, `kSecCodeInfoChosenSignature`, `kSecCodeInfoSignerInfoSKID`, `kSecCodeInfoTotalSignatures`),  
  five `errSecCS*` enumerators, `kSecCSMaxSignatures` and the enumerators of `SecQWACTLSBindingError`.
- Their pages say macOS 10.0, which is no release (the same pages say iOS 2.0 and visionOS 1.0).  
  The open source release of 26.5 ends at `errSecCSRemoteSignerFailed` (-66990) and has none of them,  
  so they are newer than 26.5.
- The generator has no Open SDK of 27.0, so no `.tbd` has the variables yet (`data/symbols/doc/Security.txt` names the release)  
  and the headers do not declare the enumerators (their values have no public source); they come with such an Open SDK.
- Not gaps: `SecTransformCustomGetAttribute` is exported as `_SecTranformCustomGetAttribute` (the `__asm__` name in `SecCustomTransform.h`),  
  and `sec_object_t` is declared by `SecProtocolObject.h`.

**Chosen by the generator:** the release 27.0 of these names: the conservative choice, as they are newer than 26.5.

---

### `IOKit` device families

**Files:**

- `lib/frameworks.sh` (`iokit_families`, `fw_tbd`)
- `data/USBCompat.h.in`
- `helpers/write_licenses.py`

**Sources:**

- [IOKitUser](https://github.com/apple-oss-distributions/IOKitUser/tree/IOKitUser-100231.120.3): [`Modules/IOKit.modulemap`](https://github.com/apple-oss-distributions/IOKitUser/blob/IOKitUser-100231.120.3/Modules/IOKit.modulemap), the target `IOKit` of its Xcode project
- the Xcode projects of [IOStorageFamily](https://github.com/apple-oss-distributions/IOStorageFamily/tree/IOStorageFamily-337.100.1), [IOCDStorageFamily](https://github.com/apple-oss-distributions/IOCDStorageFamily/tree/IOCDStorageFamily-62), [IODVDStorageFamily](https://github.com/apple-oss-distributions/IODVDStorageFamily/tree/IODVDStorageFamily-46), [IOBDStorageFamily](https://github.com/apple-oss-distributions/IOBDStorageFamily/tree/IOBDStorageFamily-26), [IOHIDFamily](https://github.com/apple-oss-distributions/IOHIDFamily/tree/IOHIDFamily-2238.120.5), [IOGraphics](https://github.com/apple-oss-distributions/IOGraphics/tree/IOGraphics-600)
- [IOUSBFamily](https://github.com/apple-oss-distributions/IOUSBFamily/tree/IOUSBFamily-560.4.2) 560.4.2 (headers); [630.4.5](https://github.com/apple-oss-distributions/IOUSBFamily/tree/IOUSBFamily-630.4.5) (compared; [`Headers/USBHub.h`](https://github.com/apple-oss-distributions/IOUSBFamily/blob/IOUSBFamily-630.4.5/IOUSBFamily/Headers/USBHub.h), [`Classes/AppleUSBOHCI_RootHub.cpp`](https://github.com/apple-oss-distributions/IOUSBFamily/blob/IOUSBFamily-630.4.5/AppleUSBOHCI/Classes/AppleUSBOHCI_RootHub.cpp),  
  [`Classes/AppleUSBUHCI_RootHub.cpp`](https://github.com/apple-oss-distributions/IOUSBFamily/blob/IOUSBFamily-630.4.5/AppleUSBUHCI/Classes/AppleUSBUHCI_RootHub.cpp), [`Classes/AppleUSBEHCIHubInfo.cpp`](https://github.com/apple-oss-distributions/IOUSBFamily/blob/IOUSBFamily-630.4.5/AppleUSBEHCI/Classes/AppleUSBEHCIHubInfo.cpp), [`PortStatusGatherer.m`](https://github.com/apple-oss-distributions/IOUSBFamily/blob/IOUSBFamily-630.4.5/USBProberV2/PortStatusGatherer.m))
- [IOSerialFamily](https://github.com/apple-oss-distributions/IOSerialFamily/tree/IOSerialFamily-93.200.2) 93.200.2: [`IOSerialFamily.xcodeproj`](https://github.com/apple-oss-distributions/IOSerialFamily/blob/IOSerialFamily-93.200.2/IOSerialFamily.xcodeproj/project.pbxproj), [`APPLE_LICENSE`](https://github.com/apple-oss-distributions/IOSerialFamily/blob/IOSerialFamily-93.200.2/APPLE_LICENSE) (APSL 1.1)
- [xnu](https://github.com/apple-oss-distributions/xnu/tree/xnu-12377.121.6): [`iokit/IOKit/Makefile`](https://github.com/apple-oss-distributions/xnu/blob/xnu-12377.121.6/iokit/IOKit/Makefile);  
  of macOS 10.15 [xnu-6153.141.1](https://github.com/apple-oss-distributions/xnu/tree/xnu-6153.141.1): [`iokit/IOKit/Makefile`](https://github.com/apple-oss-distributions/xnu/blob/xnu-6153.141.1/iokit/IOKit/Makefile), [`iokit/IOKit/IORPC.h`](https://github.com/apple-oss-distributions/xnu/blob/xnu-6153.141.1/iokit/IOKit/IORPC.h)
- the tags of macOS 10.14 and 10.15 ([IOKitUser-1483.260.4](https://github.com/apple-oss-distributions/IOKitUser/tree/IOKitUser-1483.260.4): `IOKitUser.xcodeproj`, `hid.subproj/IOHIDUserDevice.h`;  
  [IOHIDFamily-1090.270.6](https://github.com/apple-oss-distributions/IOHIDFamily/tree/IOHIDFamily-1090.270.6), [IOHIDFamily-1446.140.2](https://github.com/apple-oss-distributions/IOHIDFamily/tree/IOHIDFamily-1446.140.2),  
  [IOKitUser-1726.140.1](https://github.com/apple-oss-distributions/IOKitUser/tree/IOKitUser-1726.140.1))
- Apple's documentation of the kernel ([developer.apple.com/documentation/kernel](https://developer.apple.com/documentation/kernel), pages downloaded 2026-11-26/27)
- [libusb](https://github.com/libusb/libusb/tree/v1.0.30) 1.0.30: [`os/darwin_usb.c`](https://github.com/libusb/libusb/blob/v1.0.30/libusb/os/darwin_usb.c)
- [Libinfo](https://github.com/apple-oss-distributions/Libinfo/tree/Libinfo-600): [`APPLE_LICENSE`](https://github.com/apple-oss-distributions/Libinfo/blob/Libinfo-600/APPLE_LICENSE) (the APSL 1.1 text)
- [distribution-macOS](https://github.com/apple-oss-distributions/distribution-macOS): `release.json`

**Details:**

The headers of `IOKit.framework` for storage, HID (keyboards, mice, game controllers), graphics, I²C and USB devices  
(`IOKit/hid/IOHIDManager.h`, `IOKit/usb/IOUSBLib.h`, ...), which libusb, hidapi and SDL include, and of serial ports  
(`IOKit/serial/IOSerialKeys.h`, `ioss.h`), which libserialport includes.

#### The headers

- The families: the modules `storage` (without `storage/ata`), `hid`, `hidsystem`, `graphics`, `i2c`, `ndrvsupport`, `serial` and `usb`  
  of IOKitUser's `Modules/IOKit.modulemap`.
- The headers of each directory: the `PBXCopyFilesBuildPhase` of the Xcode project that copies  
  them to `IOKit.framework/Versions/A/Headers/<dir>`:
  - IOStorageFamily, IOCDStorageFamily, IODVDStorageFamily, IOBDStorageFamily: `storage/`,  
    then `unifdef -UKERNEL` as the shell script phase of the same projects does;
  - IOHIDFamily (target `InstallHeaders`): `hid/` and `hidsystem/` in part;
  - IOKitUser (target `IOKit`): the rest of `hid/` and `hidsystem/`, and `graphics/IOGraphicsLib.h`;
  - IOGraphics (targets `IOGraphics Headers`, `IONDRVSupport Headers`): `graphics/`, `i2c/`, `ndrvsupport/`;
  - IOUSBFamily (the `CopyFiles` phase with the destination `IOKit.framework/Versions/A/Headers/usb`): `usb/`,  
    `USB.h`, `USBSpec.h`, `IOUSBLib.h` and `IOUSBUserClient.h`, copied as they are (their kernel parts are under `#if KERNEL`).  
    The other headers of the project go to `Kernel.framework` and are not installed.
  - IOSerialFamily (the two `CopyFiles` phases with the destination `IOKit.framework/Versions/A/Headers/serial`): `serial/`,  
    `IOSerialKeys.h` and `ioss.h`, copied as they are (the project has no `unifdef` phase; the kernel part of `IOSerialKeys.h`  
    is under `#if KERNEL`).
- IOUSBFamily 560.4.2 and not the last tag, 630.4.5: `USB.h` of 630.4.5 is an empty file (as are many other headers of that tag),  
  and `IOUSBLib.h` needs its types; 560.4.2 is the newest tag that has it. The two tags differ in the userspace headers  
  in one comment of `IOUSBLib.h` and four constants of `USBSpec.h` (`kUSBFunctionRemoteWakeCapableBit` and three more).
- `IOKit/IOUserServer.h` (with `kIOUserServerClassKey`, `kIOUserServerNameKey`, `kIOUserServerTagKey`): xnu's `iokit/IOKit/Makefile`  
  lists it in `INSTALL_IF_MI_LIST`, the headers that go to `IOKit.framework/Headers`, as the other headers of this directory  
  (it is copied after `unifdef`, as they are; the DriverKit parts are under `DRIVERKIT_PRIVATE`).
- The full Open SDKs of macOS 10.14 and 10.15 install the headers of these lists that their tags have:
  - xnu: `IOMapTypes.h` is newer than macOS 10.15, `IORPC.h` and `IOUserServer.h` than 10.14. In the xnu of 10.15  
    ([xnu-6153.141.1](https://github.com/apple-oss-distributions/xnu/blob/xnu-6153.141.1/iokit/IOKit/IORPC.h)) `IORPC.h`, which `IOUserServer.h` includes, is C++ only  
    (its `extern "C"` and `class` are not under `__cplusplus`); its `Makefile` installs both (`INSTALL_MI_LIST`), so does the Open SDK.
  - IOKitUser: `pwr_mgt/IOPMAssertionCategories.h` is newer than 10.15; the IOKitUser of 10.14  
    ([IOKitUser-1483.260.4](https://github.com/apple-oss-distributions/IOKitUser/tree/IOKitUser-1483.260.4)) has `IOHIDUserDevice.h` in `hid.subproj` and installs it with  
    the phase "Copy HID Private Headers", so `hidsystem/IOHIDUserDevice.h` is not in that Open SDK.
  - IOHIDFamily: `hid/IOHIDDeviceKeys.h`, `IOHIDDeviceTypes.h`, `IOHIDEventServiceKeys.h` and `IOHIDEventServiceTypes.h` are newer than 10.14.

#### Constants appended to `usb/USB.h`

`data/USBCompat.h.in`, with the notice of `helpers/notice.py`: the enumerators that `USB.h` lacks,  
from Apple's documentation of the kernel:
- `kUSBDeviceSpeedSuperPlus`, `kUSBDeviceSpeedSuperPlusBy2` and `kUSBReEnumerate*`: libusb uses them;  
  the pages are `1646359-anonymous` (the enumeration of `kUSBDeviceSpeedLow`) and `usbreenumerateoptions`;
- the other `kUSB*` constants of the enumerations that the same documentation numbers `1643xxx` and `1646xxx` (the  
  enumerations of the old `USB.h`: hub, billboard, notification and root hub constants), name and value as the pages declare them;
- 38 of them are also in IOUSBFamily 630.4.5 with the same value.

#### Symbols

The declarations of these headers (as for the other frameworks), defined in IOKitUser.
- `IOKit.tbd` gets nothing from `usb/`: `IOUSBLib.h` is the interface of a CFPlugIn (UUID macros and structures of function pointers,  
  no function), `IOUSBUserClient.h` only constants.

#### Licenses and tags

- Licenses: APSL 2.0; the headers of IOGraphics carry the APSL 1.1 notice, its text is the `APPLE_LICENSE` of Libinfo.  
  IOSerialFamily: APSL 1.1, its own `APPLE_LICENSE`.  
  IOHIDFamily has no license file (the notice of `IOHIDKeys.h` and the APSL 2.0 text of xnu).
- Tags: `release.json` of distribution-macOS for 10.14 to 26.5 (see [Manifests](#manifests)), except IOUSBFamily:  
  `release.json` does not list it, its manifest lines are `fixed` with the tag 560.4.2; nor IOSerialFamily: `fixed` with its newest tag,  
  93.200.2 (its two headers are the same as in 93); for 10.14 the same tag comes from the `release.json` of 10.14.5 (`earlier`);  
  the core-only releases (10.9 to 10.13) do not have these projects.

#### Not in the Open SDK

- `storage/IOFireWireStorageCharacteristics.h` of the module map belongs to IOFireWireSerialBusProtocolTransport  
  and is not installed.
- Not in `storage/`: the enumerators of Apple's documentation of the kernel that the headers declare only for the kernel  
  (`kIOStorageAccess*`, `kIOStorageOption*`, `kIOStoragePriority*`, `kIOStorageProvisionType*`, `kIOStorageSynchronizeOption*`  
  of `IOStorage.h`, `IOPartitionScheme.h`, ...: they are under `#ifdef KERNEL`, which `unifdef -UKERNEL` removes, as in the  
  projects' own build), and `kCDFeatures*` and `kDVDFeatures*`, which no open release of IOCDStorageFamily  
  or IODVDStorageFamily declares.
- Not in `usb/USB.h`: the four `kUSBFunctionRemoteWake*`/`kUSBLowPowerSuspendStateBit` names, whose value 630.4.5 gives as 0 and 1 but the pages  
  as `IOUSBBit(0)` and `IOUSBBit(1)`; and the constants of the `IOUSBHostFamily` of the kernel (`kIOUSB*`, `kUSBHost*`, the `tIOUSB*`  
  and `tUSBHost*` enumerations): that project is not open, and its headers go to `Kernel.framework`.
- Not in `IOKit.tbd`: `IORPCMessageFromMach` (declared in `IORPC.h`; no open source exports it from `IOKit`: xnu defines it for the kernel,  
  DriverKit is not part of the Open SDK) and `IONDRVLibrariesInitialize` (a kernel function of IOGraphics, which has only  
  `_IONDRVLibrariesInitialize` in `IONDRVLibraries.h`, a header that is not installed).
- Not installed: `hidsystem/IOHIDEventSystemClient.h` and `hidsystem/IOHIDServiceClient.h`  
  (IOKitUser `hidsystem.subproj`): IOKitUser builds their functions from  
  `hid.subproj/IOHIDEventSystemClient.c` and `IOHIDServiceClient.c`, which are empty in the open source releases  
  (`IOKitUser` of macOS 14.3 to 26.5), so no open source defines them.

---

### Link stubs from Apple's documentation

**Files:**

- `data/symbols/doc/`
- `data/symbols/CoreGraphics-extra.txt`
- `data/symbols/Carbon-extra.txt`
- `tools/doc_symbols.py`
- `lib/frameworks.sh`
- `data/libraries.txt`
- `data/frameworks.txt`

**Sources:**

- [Apple's documentation](https://developer.apple.com/documentation) (each list names the days its pages were fetched; the pages of the frameworks  
  and of [VNRequest](https://developer.apple.com/documentation/vision/vnrequest) give the first releases, downloaded 2026-11-26/27,  
  or 2026-12-22 for CoreMIDI, CoreBluetooth, ScreenCaptureKit, UserNotifications, CoreLocation, LocalAuthentication and ServiceManagement)
- GNUstep: [libs-base](https://github.com/gnustep/libs-base/tree/f3d4795594c5) f3d4795 (`Headers/Foundation`), [libs-gui](https://github.com/gnustep/libs-gui/tree/af9ee9812aae) af9ee98 (`Headers/AppKit`) (LGPL; names only)
- [winit](https://github.com/rust-windowing/winit/tree/b1a0534) b1a0534: [`winit-appkit/src/ffi.rs`](https://github.com/rust-windowing/winit/blob/b1a0534/winit-appkit/src/ffi.rs), [`winit-appkit/src/window_delegate.rs`](https://github.com/rust-windowing/winit/blob/b1a0534/winit-appkit/src/window_delegate.rs)
- [GLFW](https://github.com/glfw/glfw/tree/92dcf4c) 92dcf4c: [`src/cocoa_init.m`](https://github.com/glfw/glfw/blob/92dcf4c/src/cocoa_init.m)
- [neovide](https://github.com/neovide/neovide/tree/95c913b) 95c913b: [`src/window/application/macos/hotkey.rs`](https://github.com/neovide/neovide/blob/95c913b/src/window/application/macos/hotkey.rs)
- [acsandmann/rift](https://github.com/acsandmann/rift/tree/2d28eac) 2d28eac: [`src/sys/carbon.rs`](https://github.com/acsandmann/rift/blob/2d28eac/src/sys/carbon.rs)
- [anomalyco/hex](https://github.com/anomalyco/hex/tree/3b936b9) 3b936b9, [MystikoLab/rustcast](https://github.com/MystikoLab/rustcast/tree/6f5d1aa) 6f5d1aa, [qingjian](https://github.com/qingjian-team/qingjian/tree/d75ca0e) d75ca0e, [zed](https://github.com/zed-industries/zed/tree/ed8dc1b) ed8dc1b, [n2ray/xdesk](https://github.com/n2ray/xdesk/tree/1f9a0cf) 1f9a0cf, [enigo](https://github.com/enigo-rs/enigo/tree/v0.6.1) 0.6.1, [rdev](https://github.com/Narsil/rdev/tree/0e2a1c8) 0.5.3 (0e2a1c8):  
  their `extern` blocks for Carbon (the files are named in `data/symbols/Carbon-extra.txt`)
- [WebKit](https://github.com/WebKit/WebKit/tree/4940531db2fa) 4940531 (Apple's own open source project, BSD-2-Clause): [`Source/WebKit/Configurations/WebKit.xcconfig`](https://github.com/WebKit/WebKit/blob/4940531db2fa/Source/WebKit/Configurations/WebKit.xcconfig),  
  [`Configurations/WebKitProjectPaths.xcconfig`](https://github.com/WebKit/WebKit/blob/4940531db2fa/Configurations/WebKitProjectPaths.xcconfig), [`Configurations/SDKVariant.xcconfig`](https://github.com/WebKit/WebKit/blob/4940531db2fa/Configurations/SDKVariant.xcconfig), [`Configurations/Version.xcconfig`](https://github.com/WebKit/WebKit/blob/4940531db2fa/Configurations/Version.xcconfig)
- for the install names: the projects of the table under [Install names](#install-names)

**Details:**

Full Open SDK only. Apple publishes no source code of these frameworks (except WebKit and OpenDirectory, see note 4 of [the frameworks](#the-frameworks)):  
the Open SDK has only their `.tbd`, no headers, except [a part of those of CoreGraphics](#the-headers-of-coregraphics)  
(for most macros, enumerators and structs the documentation does not give the values or the order of the fields).  
They are for languages and packages that declare what they use themselves (Rust crates, for example):  
a crate that calls `CGMainDisplayID` declares it and links `-framework CoreGraphics`; the stub lets that link work.

#### The symbols

- The C functions and global variables and constants that Apple's documentation lists for macOS  
  (the page of each symbol is in its line of `data/symbols/doc/<name>.txt`, with the release that brought it).
- `tools/doc_symbols.py` makes the lists from the JSON form of  
  the pages (`developer.apple.com/tutorials/data/documentation/...`).
- A name is left out if all its documented Objective-C declarations for macOS start with `static`.  
  This includes declarations in `variantOverrides` on Swift pages. A function marked as renamed on macOS  
  is kept because its old name can remain available for binary compatibility (for example, `CMTimebaseCopyMaster`).
- The full Open SDK of a release has the symbols of that release and earlier.
- The pages: the Swift pages of the framework and the pages they refer to; some symbols have only an  
  Objective-C page (`developer.apple.com/documentation/appkit/nsbeep`, for example).
- A page whose `metadata.platforms` is missing or does not name macOS counts if the platforms of its declaration  
  name macOS (`CGDisplayStreamCreate`, `CGWindowListCreateImage`, `AudioServicesPlaySystemSoundWithDetails`);  
  it has no release then ("-": in every Open SDK), or that of the other platforms from 26.0 on, which share the number.
- The framework of a symbol is the module that its page names. The Swift pages list constants that other  
  frameworks define under Foundation (members of `NSNotification.Name`, `NSAttributedString.Key`, ...);  
  for them the Objective-C page (`developer.apple.com/documentation/appkit/<name>`) names the framework.
- Where there is no such page: the headers of GNUstep, which follow the split of Apple's frameworks  
  (`libs-base` `Headers/Foundation`, `libs-gui` `Headers/AppKit`). A constant under Foundation that only `libs-gui` declares goes to AppKit;  
  a member of an extension that neither declares is left out.

**Not in the Open SDK:**
- Names with a leading underscore, which the pages of Swift initializers give  
  (`_CTFontCreateWithName` on the page of `CTFont.init(_:size:)`, for example).
- From WebKit's own sources (WebKit 4940531, newer than macOS 26.5, so the release of a name is not known):  
  the constants of its public headers that the documentation does not list, the C functions of its Private headers  
  (`WKStringCreateWithUTF8CString`, ...), the re-export of WebKitLegacy and libobjc (`WebKit.xcconfig`),  
  and the private symbols of CoreGraphics, CoreText and QuartzCore that its `spi/` headers declare  
  (no project of [TESTED.md](TESTED.md) needs them).

**Checks:** WebKit's own headers (WebKit 4940531) declare all 85 names of the WebKit list; that is a check, not a source.

**Limits:**
- Very old symbols stay in the lists as long as the page names macOS: the File Manager of CoreServices (`FSGetCatalogInfo`,  
  `PBGetCatalogInfoSync`, ... of 10.0 to 10.5), the Web Services constants `kWS...` (10.2) and `pi` (10.0); the page says  
  deprecated, not removed, and no open source says which release still exports them.
- The documentation does not say which symbols exist on only one architecture: every symbol is in the stub for x86_64  
  and arm64. A symbol that a release of macOS does not export links, but the program stops at start with "symbol not found".
- CoreMedia's stub also has eight renamed functions whose documented declaration is `static` (`CMTimebaseCopyMaster`,  
  `CMTimebaseSetMasterClock`, ...); no open source says which releases export the old names.

#### The frameworks

The framework of each list is the module that the pages of Apple's documentation name.  
`data/frameworks.txt` has the first macOS release of every framework of the full Open SDK: the platform "macOS 10.11+" of the  
framework's page (`developer.apple.com/documentation/metal`, pages downloaded 2026-11-26/27, those of the seven frameworks  
from CoreMIDI to ServiceManagement in the table below 2026-12-22); for Vision, whose page names none, that of `VNRequest` (10.13).  
The Open SDK of an older release leaves the framework out (Metal and MetalKit before 10.11, Vision before 10.13,  
UniformTypeIdentifiers before 11.0, ScreenCaptureKit before 12.3). Carbon, OpenGL and Cocoa have no page that names a release: `-`, older than every release of the Open SDK.  
Every framework has every architecture of the release (no public source says otherwise).

| Framework | Modules of the documentation | Notes |
|---|---|---|
| Foundation, CoreGraphics, AppKit, CoreText, CoreVideo | the framework's own | |
| QuartzCore | "Core Animation" | |
| Metal | "Metal" | [1] |
| CoreAudio | "Core Audio", "Core Audio Types" | |
| AudioToolbox | "Audio Toolbox" | |
| ApplicationServices | "Application Services", "ColorSync" | [2] |
| Carbon | none | [below](#carbon) |
| CoreServices | "Core Services" | [FSEvents](#coreservicesfseventsh-and-its-symbols) |
| AVFoundation, CoreMedia, ImageIO, Vision, MetalKit | "AVFoundation", "Core Media", "Image I/O", "Vision", "MetalKit" | [3] |
| WebKit, UniformTypeIdentifiers, OpenDirectory | "WebKit", "Uniform Type Identifiers", "Open Directory" | [4] |
| CoreMIDI, CoreBluetooth, CoreLocation | "Core MIDI", "Core Bluetooth", "Core Location" | |
| ScreenCaptureKit, UserNotifications | "ScreenCaptureKit", "User Notifications" | |
| LocalAuthentication, ServiceManagement | "Local Authentication", "Service Management" | |

1. The pages of four `NS...` constants (`NSProcessPerformanceProfileDefault`, `NSDeviceCertificationiPhonePerformanceGaming`, ...)  
   name Metal as their module, so they are in the stub of Metal.
2. ColorSync is a framework inside ApplicationServices, and the crates link its functions through ApplicationServices  
   (winit: `CGDisplayCreateUUIDFromDisplayID`, `CGDisplayGetDisplayIDFromUUID`,  
   with a comment that ColorSync is part of ApplicationServices): one list for both.  
   There is no ColorSync stub and no re-export: no open source names the re-exports of ApplicationServices.
3. - AVFoundation: the `AVMediaType...` and `AVCaptureSessionPreset...` constants, the notification names and the `AVMake...` functions;  
     the Objective-C classes are not in the stub. The documentation pages of the notification names and a few more  
     (213 pages) were fetched on 2026-11-27 because the pages that refer to them were not cached.
   - ImageIO: `kCGImageProperty...`, `kCGImageSource...`, `CGImageSource...`, ...
   - Vision: the documentation names few C symbols: the constants (`VNImageOption...`, the joint names of the pose observations,  
     `VNNormalizedIdentityRect`) and a few functions; nearly all of Vision is Objective-C classes, which the stub does not have.
   - MetalKit: `MTKTextureLoaderOption...`, `MTKModelError...` and the `MTK...FromModelIO` functions.
4. - The Objective-C pages of the constants that the Swift pages name were fetched on  
     2026-11-27 from `developer.apple.com/documentation/<framework>/<name>`.
   - The lists have the global constants (`WKWebsiteDataType...`, `UTType...`, `kOD...`) and the  
     functions of Open Directory's C interface (`ODNodeCreateWithName`, ...).
   - The stub of `OpenDirectory` carries them directly: Open Directory's project builds them in a sub-umbrella, `CFOpenDirectory`,  
     that `OpenDirectory` re-exports (`OTHER_LDFLAGS` `-sub_umbrella CFOpenDirectory`), and no `CFOpenDirectory` stub is made.
   - No Objective-C classes, as for the other stubs. The symbols come from Apple's documentation only.

#### Symbols that the documentation does not list

Open projects that declare them themselves and link them from these frameworks, so they rely on them;  
each line of the file names the project and file.

- `CoreGraphics-extra.txt`: the private functions `CGSMainConnectionID` and `CGSSetWindowBackgroundBlurRadius` (winit).
- `Carbon-extra.txt`: see [Carbon](#carbon).

#### Carbon

Carbon has no list from the documentation (it has no pages of C symbols of its own): only `Carbon-extra.txt`,  
the names that open projects declare themselves in an `extern` block with `link(name = "Carbon")`, so they rely on them.  
Each entry of the file names the projects (commit) and files.

- Keyboard layout: `TISCopyCurrentKeyboardLayoutInputSource`, `TISGetInputSourceProperty`,  
  `kTISPropertyUnicodeKeyLayoutData`, `LMGetKbdType` (winit; GLFW uses the same four from the HIToolbox bundle,  
  which is a framework inside Carbon), and `UCKeyTranslate`.
- Text Input Sources: `TISCopyCurrentKeyboardInputSource` (enigo, rdev), `TISCopyCurrentASCIICapableKeyboardLayoutInputSource`  
  (enigo), `TISCreateInputSourceList` (hex, rustcast), `TISSelectInputSource` (rustcast), `TISEnableInputSource`,  
  `TISRegisterInputSource` (qingjian), and the constants `kTISProperty*`, `kTISCategoryKeyboardInputSource`, `kTISType*`  
  and `kTISNotifySelectedKeyboardInputSourceChanged` (hex, zed, xdesk, qingjian).  
  The constants are `CFStringRef` data symbols, the others functions; the stub lists both kinds the same way.
- Event handlers and hot keys: `RegisterEventHotKey`, `UnregisterEventHotKey`, `InstallEventHandler`, `RemoveEventHandler`,  
  `GetApplicationEventTarget`, `GetEventParameter` (neovide), `GetEventKind` (rift; hex).  
  Apple's page of the Carbon Event Manager guide ([Tasks/CarbonEventsTasks.html](https://developer.apple.com/library/archive/documentation/Carbon/Conceptual/Carbon_Event_Manager/Tasks/CarbonEventsTasks.html))  
  names `InstallEventHandler`, `RemoveEventHandler`, `GetApplicationEventTarget`, `GetEventKind` and `GetEventParameter` too.
- Which of them HIToolbox exports on its own and which Carbon re-exports is not known from an open source: all are in the stub  
  of Carbon, as the projects link them with `-framework Carbon`.
- Apple's documentation puts `UCKeyTranslate` in Core Services (the stub of CoreServices has it too);  
  winit links it with `-framework Carbon`, so it is in the stub of Carbon,  
  as there is no re-export of CoreServices by Carbon in an open source.

#### Install names

All are `/System/Library/Frameworks/<Name>.framework/Versions/<V>/<Name>`; the column `Versions/` gives `<V>`,  
the directory of the version in the bundle (see [framework layout](#framework-layout-and-cocoaframework)).  
"The full path" in the notes means that the source names exactly this path.

| Framework | `Versions/` | Sources |
|---|---|---|
| Foundation | C | dyld's source, see [below](#install-names-of-foundation-coreservices) |
| CoreGraphics, Carbon, QuartzCore, ApplicationServices | A | python-build-standalone, maiko [1] |
| AppKit | C | python-build-standalone, maiko [1] |
| CoreText | A | python-build-standalone [1] |
| CoreVideo, Metal, CoreAudio, AudioToolbox | A | maiko [1] |
| AVFoundation | A | tymbal [2] |
| CoreMedia | A | wireshark [2] |
| ImageIO | A | ctx [2] |
| Vision | A | markitai [2] |
| MetalKit | A | pulp, fono [2] |
| WebKit | A | WebKit's own `WebKit.xcconfig`, Webviews.jl, gosx [3] |
| UniformTypeIdentifiers | A | python-build-standalone [1] |
| OpenDirectory | A | OpenDirectory-146 [3] |
| CoreMIDI, CoreBluetooth, CoreLocation, LocalAuthentication | A | Natron [4] |
| ScreenCaptureKit | A | Voicebox [4] |
| UserNotifications, ServiceManagement | A | BTLEmap [4] |

1. The lists of macOS system libraries of [astral-sh/python-build-standalone](https://github.com/astral-sh/python-build-standalone/tree/139273f) 139273f, [`src/validation.rs`](https://github.com/astral-sh/python-build-standalone/blob/139273f/src/validation.rs) (MPL-2.0),  
   and [michidk/maiko](https://github.com/michidk/maiko/tree/f984528) f984528, [`crates/patcher/src/macos.rs`](https://github.com/michidk/maiko/blob/f984528/crates/patcher/src/macos.rs) (MIT).
2. - AVFoundation: [odvcencio/tymbal](https://github.com/odvcencio/tymbal/tree/9184eeb) 9184eeb, [`internal/coreaudio/permission_darwin.go`](https://github.com/odvcencio/tymbal/blob/9184eeb/internal/coreaudio/permission_darwin.go) (MIT; the full path, from which a Go  
     program imports `AVMakeRectWithAspectRatioInsideRect`).
   - CoreMedia: [wireshark/wireshark](https://github.com/wireshark/wireshark/tree/f09629a) f09629a, [`CMakeLists.txt`](https://github.com/wireshark/wireshark/blob/f09629a/CMakeLists.txt) (GPL-2.0; the full path in a dyld message in a comment).
   - ImageIO: [ctxrs/ctx](https://github.com/ctxrs/ctx/tree/0b117cb) 0b117cb, [`scripts/check-release-binary-compat.sh`](https://github.com/ctxrs/ctx/blob/0b117cb/scripts/check-release-binary-compat.sh) (Apache-2.0; the full path in a list of the  
     system libraries that a program may link).
   - Vision: [Ynewtime/markitai](https://github.com/Ynewtime/markitai/tree/c5d13fd) c5d13fd, [`crates/markitai-core/src/system_frameworks.rs`](https://github.com/Ynewtime/markitai/blob/c5d13fd/crates/markitai-core/src/system_frameworks.rs) (MIT; the full path that the program loads).
   - MetalKit (nothing else was found): [Generous-Corp/pulp](https://github.com/Generous-Corp/pulp/tree/f9a7b39) f9a7b39,  
     [`test/fixtures/no_editor_link_floor/test_no_editor_runtime_deps.cmake`](https://github.com/Generous-Corp/pulp/blob/f9a7b39/test/fixtures/no_editor_link_floor/test_no_editor_runtime_deps.cmake) (MIT; the full path in a recorded list of the libraries  
     a program links) and [bogdanr/fono](https://github.com/bogdanr/fono/tree/c4d7c36) c4d7c36, [`.github/workflows/ci.yml`](https://github.com/bogdanr/fono/blob/c4d7c36/.github/workflows/ci.yml) (GPL-3.0; the full path in a list of allowed system libraries).
3. - WebKit: [WebKit](https://github.com/WebKit/WebKit/tree/4940531db2fa) 4940531, [`Source/WebKit/Configurations/WebKit.xcconfig`](https://github.com/WebKit/WebKit/blob/4940531db2fa/Source/WebKit/Configurations/WebKit.xcconfig) (`PRODUCT_NAME = WebKit`,  
     `DYLIB_INSTALL_NAME_BASE` through [`Configurations/WebKitProjectPaths.xcconfig`](https://github.com/WebKit/WebKit/blob/4940531db2fa/Configurations/WebKitProjectPaths.xcconfig) to `/System/Library/Frameworks`,  
     `Versions/A/` from [`Configurations/SDKVariant.xcconfig`](https://github.com/WebKit/WebKit/blob/4940531db2fa/Configurations/SDKVariant.xcconfig)) and [`Configurations/Version.xcconfig`](https://github.com/WebKit/WebKit/blob/4940531db2fa/Configurations/Version.xcconfig)  
     (`DYLIB_COMPATIBILITY_VERSION = 1`). Also [sunoru/Webviews.jl](https://github.com/sunoru/Webviews.jl/tree/b28fb63) b28fb63, [`src/platforms/apple/Impl.jl`](https://github.com/sunoru/Webviews.jl/blob/b28fb63/src/platforms/apple/Impl.jl) (MIT; `const libWebKit` is the full path), and  
     [odvcencio/gosx](https://github.com/odvcencio/gosx/tree/08c6d78) 08c6d78, [`desktop/bind_darwin.go`](https://github.com/odvcencio/gosx/blob/08c6d78/desktop/bind_darwin.go) (MIT; the full path in its `cgo_import_dynamic` line of `WKStringCreateWithUTF8CString`).
   - OpenDirectory: apple-oss [OpenDirectory](https://github.com/apple-oss-distributions/OpenDirectory/tree/OpenDirectory-146), tag OpenDirectory-146, [`OpenDirectory.xcodeproj/project.pbxproj`](https://github.com/apple-oss-distributions/OpenDirectory/blob/OpenDirectory-146/OpenDirectory.xcodeproj/project.pbxproj)  
     (`INSTALL_PATH = /System/Library/Frameworks`, `PRODUCT_NAME = OpenDirectory`, `FRAMEWORK_VERSION = A`,  
     `DYLIB_COMPATIBILITY_VERSION = DYLIB_CURRENT_VERSION = 1`).
4. - CoreMIDI, CoreBluetooth, CoreLocation, LocalAuthentication: [NatronGitHub/Natron](https://github.com/NatronGitHub/Natron/tree/102a505) 102a505,  
     [`tools/tart/macos14-system-libs.txt`](https://github.com/NatronGitHub/Natron/blob/102a505/tools/tart/macos14-system-libs.txt) (GPL-2.0; the full path in a list of the system libraries that its programs may load).
   - ScreenCaptureKit: [Voicebox issue 391](https://github.com/jamiepine/voicebox/issues/391) (the full path in a dyld message).
   - UserNotifications, ServiceManagement: [BTLEmap issue 1](https://github.com/seemoo-lab/BTLEmap/issues/1) (the full path in the list of loaded libraries of a crash report).

---

### OpenGL.framework

**Files:**

- `data/opengl/` (`registry.txt`, `cgl-enums.txt`, `cgl-functions.txt`, `extensions.txt`)
- `helpers/gl_registry.py`
- `helpers/write_opengl_headers.py`
- `helpers/opengl_syms.py`
- `lib/frameworks.sh`
- `lib/fetch.sh`

**Sources:**

- Khronos Group: the OpenGL API Registry, [`xml/gl.xml`](https://github.com/KhronosGroup/OpenGL-Registry/blob/6af574a14089ccfee87efe230ebcdd8742859813/xml/gl.xml) of [KhronosGroup/OpenGL-Registry](https://github.com/KhronosGroup/OpenGL-Registry/tree/6af574a14089ccfee87efe230ebcdd8742859813)  
  (commit and SHA-256 in `data/opengl/registry.txt`; Apache-2.0)
- Khronos Group: [`api/KHR/khrplatform.h`](https://github.com/KhronosGroup/EGL-Registry/blob/aa39a34729e6d20b0b982e279c351976a5c91075/api/KHR/khrplatform.h) of [KhronosGroup/EGL-Registry](https://github.com/KhronosGroup/EGL-Registry/tree/aa39a34729e6d20b0b982e279c351976a5c91075) aa39a34 (the C types; facts only)
- [servo/cgl-rs](https://github.com/servo/cgl-rs/tree/d97cc08) d97cc08: [`src/cgl.rs`](https://github.com/servo/cgl-rs/blob/d97cc08/src/cgl.rs) (MIT or Apache-2.0)
- [ValveSoftware/vogl](https://github.com/ValveSoftware/vogl/tree/434dcc5) 434dcc5: [`glspec/cglenum.spec`](https://github.com/ValveSoftware/vogl/blob/434dcc5/glspec/cglenum.spec) (MIT, "hand generated"), [`glspec/cgl.spec`](https://github.com/ValveSoftware/vogl/blob/434dcc5/glspec/cgl.spec)
- [apitrace](https://github.com/apitrace/apitrace/tree/28bb3ab) 28bb3ab: [`dispatch/glimports.hpp`](https://github.com/apitrace/apitrace/blob/28bb3ab/dispatch/glimports.hpp) (MIT), [`specs/cglapi.py`](https://github.com/apitrace/apitrace/blob/28bb3ab/specs/cglapi.py)
- [factor/factor](https://github.com/factor/factor/tree/f05a4e9) f05a4e9: [`basis/core-graphics/core-graphics.factor`](https://github.com/factor/factor/blob/f05a4e9/basis/core-graphics/core-graphics.factor) (BSD)
- [mesa](https://gitlab.freedesktop.org/mesa/mesa/-/tree/7564f95) 7564f95 ([gitlab.freedesktop.org/mesa/mesa](https://gitlab.freedesktop.org/mesa/mesa)): [`src/glx/apple/apple_cgl.h`](https://gitlab.freedesktop.org/mesa/mesa/-/blob/7564f95/src/glx/apple/apple_cgl.h),  
  [`apple_cgl.c`](https://gitlab.freedesktop.org/mesa/mesa/-/blob/7564f95/src/glx/apple/apple_cgl.c), [`apple_visual.c`](https://gitlab.freedesktop.org/mesa/mesa/-/blob/7564f95/src/glx/apple/apple_visual.c), [`apple_glx_context.c`](https://gitlab.freedesktop.org/mesa/mesa/-/blob/7564f95/src/glx/apple/apple_glx_context.c) (MIT)
- [wine-mirror/wine](https://github.com/wine-mirror/wine/tree/ecca8e7) ecca8e7: [`dlls/winemac.drv/opengl.c`](https://github.com/wine-mirror/wine/blob/ecca8e7/dlls/winemac.drv/opengl.c) (LGPL-2.1)
- [XQuartz/xorg-server](https://github.com/XQuartz/xorg-server/tree/0ea9b59) 0ea9b59: [`hw/xquartz/GL/indirect.c`](https://github.com/XQuartz/xorg-server/blob/0ea9b59/hw/xquartz/GL/indirect.c) (MIT)
- [baldurk/renderdoc](https://github.com/baldurk/renderdoc/tree/762d40b) 762d40b: [`renderdoc/driver/gl/cgl_platform.cpp`](https://github.com/baldurk/renderdoc/blob/762d40b/renderdoc/driver/gl/cgl_platform.cpp) (MIT)
- [GLFW](https://github.com/glfw/glfw/tree/92dcf4c) 92dcf4c: [`include/GLFW/glfw3.h`](https://github.com/glfw/glfw/blob/92dcf4c/include/GLFW/glfw3.h)
- [raysan5/raylib](https://github.com/raysan5/raylib/tree/e045e8f) e045e8f: [`src/rlgl.h`](https://github.com/raysan5/raylib/blob/e045e8f/src/rlgl.h)
- [Syphon/Syphon-Framework](https://github.com/Syphon/Syphon-Framework/tree/f476167) f476167: [`SyphonGLVertices.h`](https://github.com/Syphon/Syphon-Framework/blob/f476167/SyphonGLVertices.h), [`SyphonServerGLVertices.h`](https://github.com/Syphon/Syphon-Framework/blob/f476167/SyphonServerGLVertices.h)
- [godotengine/godot](https://github.com/godotengine/godot/tree/7c97c29) 7c97c29: [`thirdparty/glad/gl.c`](https://github.com/godotengine/godot/blob/7c97c29/thirdparty/glad/gl.c)
- Apple's archived [OpenGL Programming Guide for Mac](https://developer.apple.com/library/archive/documentation/GraphicsImaging/Conceptual/OpenGL-MacProgGuide)

**Details:**

OpenGL is the old 3D graphics interface (`glDrawArrays`, ...); CGL is the part of macOS that creates its contexts (`CGLCreateContext`).  
Headers and install name only come from open sources; Apple's headers and libraries are not read.  
The headers are written by the generator at build time from the data files, not copied.
- **OpenGL itself** (names, values and signatures of the functions and tokens of `gl.h`, `gl3.h`, `glext.h`):  
  `gl.xml`, downloaded by the step `fetch`. The C types are those of Khronos' `KHR/khrplatform.h` (`int8_t`, `float`, `intptr_t`, ...).
- **Which header has what.** The headers are named as open projects include them:
  - `<OpenGL/gl.h>`, `<OpenGL/OpenGL.h>`, `<OpenGL/CGLTypes.h>`, `<OpenGL/CGLCurrent.h>`, `<OpenGL/CGLRenderers.h>`: mesa
  - `<OpenGL/OpenGL.h>`, `<OpenGL/CGLDevice.h>`, `<OpenGL/CGLIOSurface.h>`: apitrace
  - `<OpenGL/gl.h>`, `<OpenGL/gl3.h>`, `<OpenGL/gl3ext.h>`: GLFW (with `GLFW_INCLUDE_GLCOREARB` and `GLFW_INCLUDE_GLEXT`)
  - `<OpenGL/glext.h>`: raylib
  - `<OpenGL/gltypes.h>`: Syphon-Framework
- **The profiles of `gl.h` and `gl3.h`:**
  - `gl.h` is the legacy profile: what `gl.xml` requires for OpenGL 1.0 to 2.1 in the compatibility profile.
  - `gl3.h` is the core profile: OpenGL 1.0 to 4.1 without what the registry removes for it.
  - The limit 2.1 / 3.2 to 4.1 is the one of the contexts that `kCGLOGLPVersion_Legacy`, `_3_2_Core` and `_GL4_Core` select  
    (`data/opengl/cgl-enums.txt`; Apple's archived guide names Legacy and 3.2 Core).
  - `gl.h` and `gl3.h` may be included together. `gl3ext.h` is empty: no source says which extensions a core context has.
- **The CGL types and constants** (`CGLTypes.h`, `CGLRenderers.h`): no Khronos standard, no current Apple documentation.  
  Every value is declared by an open project that wrote it down (`data/opengl/cgl-enums.txt` names them per entry): cgl-rs, vogl, apitrace, Factor.  
  The names are also used or listed by apitrace, Wine, XQuartz, mesa, renderdoc and Apple's archived guide.  
  Values with one source: the `kCGLBad...` errors, the `kCGLRP...` renderer properties (vogl only),  
  the `kCGLOGLPVersion_...` profiles (apitrace only) and `kCGLRendererGenericFloatID` (Factor only).
- **The CGL functions** (`data/opengl/cgl-functions.txt`): those that at least two of apitrace (which also names the header of each),  
  vogl, cgl-rs, mesa, Wine, XQuartz, renderdoc and Apple's guide name. The parameter types follow mesa `apple_cgl.h` and apitrace.
- **Exports of `OpenGL.tbd`** (conservative):
  - every command that `gl.xml` requires for OpenGL 1.0 to 4.1;
  - the CGL functions above;
  - the functions of the extensions of `data/opengl/extensions.txt` (`GL_APPLE_fence`, `GL_APPLE_vertex_array_object`,  
    `GL_APPLE_vertex_array_range`, `GL_APPLE_texture_range`, `GL_APPLE_flush_buffer_range`, `GL_EXT_framebuffer_object`):  
    Apple's guide (the pages `opengl_designstrategies`, `opengl_vertexdata`, `opengl_texturedata`, `opengl_offscreen`)  
    calls each of them by name in its sample code, with no lookup. Other extensions are not exported and not declared.
- **Install name** `/System/Library/Frameworks/OpenGL.framework/Versions/A/OpenGL`: mesa `apple_cgl.c` (`OPENGL_FRAMEWORK_PATH`).  
  Godot's glad loader names the same framework by `.../OpenGL.framework/Versions/Current/OpenGL`.

**Not in the Open SDK:**
- CGL values that no source declares: the other renderer IDs, the buffer and color mode bits (`kCGLRGB888Bit`, ...),  
  the constants of `CGLProfiler.h` (apitrace only, and it notes that the header is gone), `CGLContext.h` and `CGLMacro.h`.
- CGL functions that only apitrace names: `CGLGetContextRetainCount`, `CGLReleasePBuffer`, `CGLGetPBufferRetainCount`,  
  `CGLSetFullScreenOnDisplay`; and the functions that apitrace calls undocumented.
- GLU (`glu.h`, `libGLU`) and the functions of OpenGL 4.2 and later.

**License:** `gl.xml` is licensed Apache-2.0 (`SPDX-License-Identifier: Apache-2.0` in its first comment);  
the generated `gltypes.h`, `gl.h`, `gl3.h`, `glext.h` and `gl3ext.h` carry that notice and are Apache-2.0 too.  
No header of the Registry (`glext.h`, `glcorearb.h`, MIT) is copied: the generator reads only `gl.xml`.

---

### Install names of Foundation, CoreServices

**Files:**

- `lib/frameworks.sh`
- `data/libraries.txt`

**Sources:**

- [dyld](https://github.com/apple-oss-distributions/dyld/tree/dyld-1378): [`cache_builder/NewSharedCacheBuilder.cpp`](https://github.com/apple-oss-distributions/dyld/blob/dyld-1378/cache_builder/NewSharedCacheBuilder.cpp)
- apple-oss [Security](https://github.com/apple-oss-distributions/Security/tree/Security-61901.120.67): [`OSX/libsecurity_translocate/lib/SecTranslocateLSNotification.cpp`](https://github.com/apple-oss-distributions/Security/blob/Security-61901.120.67/OSX/libsecurity_translocate/lib/SecTranslocateLSNotification.cpp)
- apple-oss [CF](https://github.com/apple-oss-distributions/CF/tree/CF-1153.18): [`CFUtilities.c`](https://github.com/apple-oss-distributions/CF/blob/CF-1153.18/CFUtilities.c)

**Details:**

- Foundation, `/System/Library/Frameworks/Foundation.framework/Versions/C/Foundation`: dyld's `NewSharedCacheBuilder.cpp` names it.
- CoreServices, `/System/Library/Frameworks/CoreServices.framework/Versions/A/CoreServices`: the frameworks inside  
  `Versions/A` of `CoreServices.framework`, which Security (`SecTranslocateLSNotification.cpp`)  
  and CF (`CFUtilities.c`) name.

---

### Framework layout and `Cocoa.framework`

**Files:**

- `lib/frameworks.sh` (`fw_layout`)
- `data/libraries.txt`
- `tests/sdk-check.py`

**Sources:**

- Apple's ["Anatomy of Framework Bundles"](https://developer.apple.com/library/archive/documentation/MacOSX/Conceptual/BPFrameworks/Concepts/FrameworkAnatomy.html)
- Apple's ["Cocoa Application Layer"](https://developer.apple.com/library/archive/documentation/MacOSX/Conceptual/OSX_Technology_Overview/CocoaApplicationLayer/CocoaApplicationLayer.html)
- ld64 of [cctools-port](https://github.com/tpoechtrager/cctools-port/tree/ef969083aecf77dee1814d6961a06b88af23edef) ef96908: [`cctools/ld64/src/ld/Options.cpp`](https://github.com/tpoechtrager/cctools-port/blob/ef969083aecf77dee1814d6961a06b88af23edef/cctools/ld64/src/ld/Options.cpp) (`Options::findFile`)
- [astral-sh/python-build-standalone](https://github.com/astral-sh/python-build-standalone/tree/139273f) 139273f: [`src/validation.rs`](https://github.com/astral-sh/python-build-standalone/blob/139273f/src/validation.rs) (MPL-2.0)
- [GLFW](https://github.com/glfw/glfw/tree/92dcf4c) 92dcf4c: [`src/cocoa_monitor.m`](https://github.com/glfw/glfw/blob/92dcf4c/src/cocoa_monitor.m), [`src/CMakeLists.txt`](https://github.com/glfw/glfw/blob/92dcf4c/src/CMakeLists.txt)

**Details:**

- The layout: the files are in `Versions/<V>`, `Versions/Current` is a link to the current version, and the top level has links  
  to `Versions/Current/<Name>` and `Headers` (and `Resources`). The page does not describe `Modules`;  
  it is linked the same way, where the framework has one (Clang finds `Name.framework/Modules/module.modulemap`).
- The letter `<V>` is that of the install name of the framework in `data/libraries.txt` (each with its source in [Install names](#install-names)).
- Why the install name must be the path of the file: a re-exported library is looked up at its install name below the Open SDK  
  plus `.tbd` (ld64: `Options::findFile`; `ld64.lld` does the same).  
  The test `tests/sdk-check.sh` compares the install name of every `.tbd` with its path.
- `Cocoa.framework` re-exports `AppKit` and `Foundation`: "The Cocoa umbrella framework (`Cocoa.framework`) imports the core Objective-C  
  frameworks for app development: AppKit, Foundation, and Core Data" ("Cocoa Application Layer").  
  There is no `CoreData` in the Open SDK, so it is not re-exported.
- `CoreGraphics` is not re-exported: GLFW's sources (`src/cocoa_monitor.m`) call `CGDisplay...` functions and its build  
  (`src/CMakeLists.txt`) links `Cocoa`, `IOKit`, `QuartzCore` and `CoreFoundation` but not `CoreGraphics`, so a program may  
  rely on one of them, but no public source says which framework gives them. With a re-export of `CoreGraphics`  
  the link of the glfw crate lacks only `UCKeyTranslate` (Carbon) and the Objective-C classes.
- Install name `/System/Library/Frameworks/Cocoa.framework/Versions/A/Cocoa`: python-build-standalone.

---

### Swift runtime stubs

**Files:**

- `lib/swift.sh`
- `helpers/swift_stubs.py`

**Source:**

- [swift.org](https://www.swift.org): the macOS toolchain package that `OPEN_SDK_SWIFT_PKG` names (`swift-<version>-RELEASE-osx.pkg`, Apache-2.0)

**Details:**

The symbols and install names of the stubs are read from its `usr/lib/swift/macosx/libswift*.dylib`.

---

### `SDKSettings.json`, `SDKSettings.plist`

**Files:**

- `lib/meta.sh`

**Sources:**

- [Clang](https://github.com/llvm/llvm-project)
- [OSXCross](https://github.com/tpoechtrager/osxcross/tree/8d457942c0237df988eb191c1c88546ad09e2696) 8d45794: [`wrapper/src/target.cpp`](https://github.com/tpoechtrager/osxcross/blob/8d457942c0237df988eb191c1c88546ad09e2696/wrapper/src/target.cpp)
- [AvailabilityVersions](https://github.com/apple-oss-distributions/AvailabilityVersions/tree/AvailabilityVersions-157.2)

**Details:**

Files that tell Clang and OSXCross the version of the Open SDK and what it supports; only the keys that they read.
- Each value: the section "Keys of SDKSettings.json" below.
- The iOS version of a macOS release (for `VersionMap`) comes from the DSL of AvailabilityVersions  
  (`data/availability-extra.dsl` for the releases after the public tags).
- `SDKSettings.plist` has only `Version`, which OSXCross reads for SDKs without a JSON file  
  (`wrapper/src/target.cpp`, `readSDKInfo`), and `OpenSDKGeneratorCommit`.

---

### iPhoneOS and iPhoneSimulator SDKs (experimental)

**Files:**

- `make-open-sdk.sh` (`--platform`), `lib/common.sh` (`set_platform`), `lib/meta.sh` (`meta_ios_settings`)
- `helpers/write_tbd.py` (`--os`), `helpers/clang_scan.py` (`configure`), `helpers/xnu_headers.py` (`--platform`)
- `data/headers-embedded/usr/include/TargetConditionals.h`
- `tests/platform-check.sh`

**Sources:**

- [xnu](https://github.com/apple-oss-distributions/xnu/tree/xnu-12377.121.6):  
  `makedefs/MakeInc.def` (the platform names), `bsd/sys/cdefs.h`  
  (`XNU_PLATFORM_iPhoneOS`, `XNU_PLATFORM_iPhoneSimulator`), the `Makefile`s that list the installed headers
- [apple-oss Libc](https://github.com/apple-oss-distributions/Libc/tree/Libc-1752.120.2):  
  `xcodescripts/headers.sh` (`PLATFORM_NAME`)
- [apple-oss Libinfo](https://github.com/apple-oss-distributions/Libinfo/tree/Libinfo-600):  
  `xcodescripts/install_files.sh` (`PLATFORM_NAME`)
- [AvailabilityVersions](https://github.com/apple-oss-distributions/AvailabilityVersions/tree/AvailabilityVersions-157.2):  
  the iOS versions up to 17.3 (the DSL ends with macOS 14.3)
- `data/availability-extra.dsl`: the iOS version of macOS 26.5 (26.5). Its sources are AvailabilityVersions-138.7, Apple's release  
  notes and public version lists, LLVM 21.1.8 `Triple.cpp` and others, named in the file
- Apple's [Xcode system requirements](https://developer.apple.com/xcode/system-requirements): Xcode 26.5 has the SDKs of iOS, tvOS,  
  watchOS, visionOS and macOS 26.5
- [Clang](https://github.com/llvm/llvm-project/tree/llvmorg-21.1.8): the triples  
  `arm64-apple-ios13.0`, `-ios13.0-simulator`, `clang/lib/Basic/Targets/OSTargets.cpp`  
  (`__ENVIRONMENT_IPHONE_OS_VERSION_MIN_REQUIRED__`), `clang/lib/Frontend/InitPreprocessor.cpp`  
  (`__APPLE_EMBEDDED_SIMULATOR__`), `clang/lib/Basic/DarwinSDKInfo.cpp`
- [xnu](https://github.com/apple-oss-distributions/xnu/tree/xnu-12377.121.6): `EXTERNAL_HEADERS/mach-o/loader.h`  
  (the platform numbers 2 of iOS and 7 of the iOS simulator, used in the tests)

**Details:**

An iOS SDK is made from the same projects as the macOS SDK; the headers carry the availability of  
every platform themselves  
(`system` has `__IOS_PROHIBITED`, which makes it an error for an iOS target).  
What differs per platform is selected by the scripts of the projects with `PLATFORM_NAME`/`PLATFORM`,  
which the generator passes:
- xnu installs its headers per platform (`sys/cdefs.h` of an iOS SDK has `__DARWIN_ONLY_64_BIT_INO_T`, the header  
  lists of the Makefiles leave out `.defs` files, `kern/`, `bsm/`, ...); `mach/mach_vm.h` is installed as  
  xnu's own `#error`.
- `libSystem.B.tbd` has the [`mach_vm_*`](#mach_vm_-on-ios-tvos-watchos-and-visionos) functions all the same.
- The Makefiles of xnu also ask the lists `SUPPORTED_EMBEDDED_PLATFORMS` and `SUPPORTED_SIMULATOR_PLATFORMS` of  
  [`makedefs/MakeInc.cmd`](https://github.com/apple-oss-distributions/xnu/blob/xnu-12377.121.6/makedefs/MakeInc.cmd#L303-L304).  
  `helpers/xnu_headers.py` sets the same lists for a Makefile that does not include that file.
- Libc installs `ar.h` and `OSThermalNotification.h` only for macOS (its script).
- The symbols of `libSystem.B.tbd` come from the same scan as for macOS, with an iOS target (`--os`),  
  and the libraries  
  keep the install names of macOS (`/usr/lib/libSystem.B.dylib`, `/usr/lib/libc++.1.dylib`, ...);  
  the targets of the `.tbd`  
  are `arm64-ios`, `arm64e-ios` (device) and `x86_64-ios-simulator`, `arm64-ios-simulator`.
- `TargetConditionals.h` takes `TARGET_OS_IOS` and `TARGET_OS_SIMULATOR` from the macros that Clang defines  
  for the target.
- `libproc.h` is left out (it needs `sys/proc_info.h`, which xnu does not install for iOS).
- Functions that iOS prohibits (`system`) are errors in the headers but stay in `libSystem.B.tbd`.
- The architectures are the standard ones of swift-build:  
  [`iOSDevice.xcspec`](https://github.com/swiftlang/swift-build/blob/470c28f62e2eb396eda7c1c57faaa8566c0ba293/Sources/SWBApplePlatform/Specs/iOSDevice.xcspec#L23-L24) (`arm64`; `arm64e`, which is in the Open SDK's iPhoneOS stub, is in  
  the same file) and [`iOSSimulator.xcspec`](https://github.com/swiftlang/swift-build/blob/470c28f62e2eb396eda7c1c57faaa8566c0ba293/Sources/SWBApplePlatform/Specs/iOSSimulator.xcspec#L23-L24) (`arm64`, `x86_64`).
- The key `LLVMTargetTripleEnvironment` (`simulator`) of `SDKSettings.json`: Clang's  
  [`DarwinSDKInfo.cpp`](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.6/clang/lib/Basic/DarwinSDKInfo.cpp#L197-L211) reads it, and  
  [`Triple.cpp`](https://github.com/llvm/llvm-project/blob/llvmorg-21.1.8/llvm/lib/TargetParser/Triple.cpp#L367) has the spelling.

**Chosen by the generator:**

- The release: an iOS SDK has the version of the macOS release (26.x, where `data/availability-extra.dsl` has the same  
  number for both); the manifests of the macOS release are used.  
  [distribution-iOS](https://github.com/apple-oss-distributions/distribution-iOS) names only a few projects per iOS release.
- The lowest deployment target: 13.0 (Clang raises arm64 simulator targets to 14.0 by itself). That is lower than  
  the 15.0 that [Xcode 26.5 supports](https://developer.apple.com/support/xcode/) for iOS and tvOS; for watchOS  
  it is 8.0 there and 7.0 here, for visionOS 1.0 in both.
- The scan target of the symbol lists: iOS 17.0 (the iOS version of macOS 14.0, as for macOS).
- `ProductName` `iOS` of `SystemVersion.plist`.
- Every library of the core SDK is taken as present on iOS with the symbols of the macOS scan; no public source lists  
  what `libSystem` of iOS lacks.

**Not in the Open SDK:** frameworks and the libraries of the full SDK (no iOS install names and symbol lists  
have a public source here), the platform directory (`iPhoneOS.platform/Developer/SDKs/`), UIKit.

---

### WatchOS, WatchSimulator, XROS and XRSimulator SDKs (experimental)

**Files:**

- `make-open-sdk.sh` (`--platform watchos|watchsimulator|xros|xrsimulator`),  
  `lib/common.sh` (`set_platform`, `plat_target`),  
  `lib/meta.sh` (`meta_ios_settings`), `lib/headers.sh`, `lib/stubs.sh`
- `helpers/write_tbd.py` (`--os`), `helpers/clang_scan.py` (`PLATFORMS`), `helpers/xnu_headers.py` (`--platform`),  
  `helpers/syscall_syms.py` and `helpers/libsystem_syms.py` (`--map-platform`),  
  `helpers/cxx_syms.py`, `helpers/avail_dsl.py` (`--platform-map`)
- `data/headers-embedded/usr/include/TargetConditionals.h`
- `tests/platform-check.sh`, `tests/programs/ios_c.c`, `ios_cxx.cpp`,  
  `ios_features.cpp`, `objc.m`, `ios_prohibited.c`, `ios_ilp32.c`, `ios_mach_vm.c`

**Sources:**

- [xnu](https://github.com/apple-oss-distributions/xnu/tree/xnu-12377.121.6):  
  `bsd/sys/cdefs.h` (`XNU_PLATFORM_WatchOS`, `XNU_PLATFORM_WatchSimulator`,  
  `XNU_PLATFORM_XROS`, `XNU_PLATFORM_XRSimulator`), `makedefs/MakeInc.def`,  
  `libsyscall/Libsyscall.xcodeproj/project.pbxproj` (`MAP_PLATFORM_watchos = iPhoneOS`),  
  `libsyscall/xcodescripts/create-syscalls.pl` (`arm64*` is the directory `arm64`), `osfmk/mach/arm/sdt_isa.h` (a  
  comment that names `arm64_32`)
- [apple-oss Libc](https://github.com/apple-oss-distributions/Libc/tree/Libc-1752.120.2): `Platforms/` (`watchos`,  
  `iphoneos`, `appletvos`; no `xros`),  
  `xcodescripts/generate_features.pl` (a simulator uses the directory of its device platform),  
  the availability macros of its headers  
  (`__WATCHOS_PROHIBITED` on `system`)
- [AvailabilityVersions](https://github.com/apple-oss-distributions/AvailabilityVersions/tree/AvailabilityVersions-157.2):  
  `availability.dsl`  
  (watchOS and visionOS versions; `data/availability-extra.dsl` for 26.x)
- [Clang](https://github.com/llvm/llvm-project/tree/llvmorg-21.1.8): the triples  
  `arm64_32-apple-watchos`, `arm64-apple-watchos-simulator`,  
  `arm64-apple-xros`, `-xros-simulator`,  
  `clang/lib/Basic/Targets/OSTargets.cpp` (`__ENVIRONMENT_WATCH_OS_VERSION_MIN_REQUIRED__`,  
  `__ENVIRONMENT_OS_VERSION_MIN_REQUIRED__` only for xrOS),  
  `clang/lib/Basic/DarwinSDKInfo.cpp` (`VersionMap.iOS_<os>`)
- [Clang 23.1.6](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.6/clang/lib/Sema/SemaDeclAttr.cpp):  
  `clang/lib/Sema/SemaDeclAttr.cpp` (`shouldInferAvailabilityAttribute`: visionOS availability inferred from iOS through that map;  
  Clang 21.1.8 does this for watchOS and tvOS only)
- [swift-build](https://github.com/swiftlang/swift-build/blob/470c28f62e2eb396eda7c1c57faaa8566c0ba293/Sources/SWBApplePlatform/Specs/xrOSSimulator.xcspec):  
  `Sources/SWBApplePlatform/Specs/xrOSSimulator.xcspec` (`release/6.3`)
- [LLVM TextAPI](https://github.com/llvm/llvm-project/tree/llvmorg-21.1.8):  
  `llvm/include/llvm/TextAPI/Architecture.def`, `llvm/include/llvm/BinaryFormat/MachO.def` and `llvm/lib/TextAPI/Target.cpp`  
  (the `.tbd` targets `arm64_32-watchos`, `arm64-xros-simulator`)
- [mach-o/loader.h](https://github.com/apple-oss-distributions/xnu/tree/xnu-12377.121.6) of xnu:  
  the platform numbers 4, 9, 11 and 12 in the tests

**Details:**

The watchOS and xrOS SDKs are made like the iOS SDKs ([above](#iphoneos-and-iphonesimulator-sdks-experimental)):  
the same projects, the  
header scripts get the platform, the symbol scans use a target of the platform, the `.tbd` files get its targets.  
Differences from iOS:
- watchOS: `arm64_32` (the 64-bit CPU with 32-bit pointers, `long` and `size_t`; Clang defines  
  `__ILP32__`) and `arm64`  
  (from watchOS 26.0; LLVM's `Triple::getMinimumSupportedOSVersion` in `llvm/lib/TargetParser/Triple.cpp`)  
  for the device,  
  `arm64` and `x86_64` for the simulator. xnu's scripts treat `arm64_32` as `arm64` (`create-syscalls.pl`;  
  the headers of  
  `mach/arm`). `tests/programs/ios_ilp32.c` checks that the types in the headers have the ILP32 sizes.
- `__WATCHOS_PROHIBITED` is a macro of the Availability headers (`system`, `exec*` use it).  
  visionOS has no such macro; what is not  
  available there is written `__API_UNAVAILABLE(..., visionos)`  
  (for example `pthread_jit_write_freeze_callbacks_np` in `pthread.h`).
- Headers that name `ios(14.0)` but not visionOS (`sys/_types/_fd_def.h` of xnu)  
  are unavailable on xrOS unless the SDK has the map  
  `VersionMap.iOS_xrOS` in `SDKSettings.json`; the map has the pairs of iOS and visionOS versions of the groups of  
  the DSL of AvailabilityVersions  
  (`17.0` to `1.0`, `17.4` to `1.1`, ... `26.5` to `26.5`).
- `TargetConditionals.h`: `TARGET_OS_WATCH` (watchOS) and `TARGET_OS_VISION`, `TARGET_OS_XR` (xrOS,  
  recognised by the compiler defining only  
  `__ENVIRONMENT_OS_VERSION_MIN_REQUIRED__`) are 1 there, `TARGET_OS_IPHONE` 1 for  
  all three; `TARGET_RT_64_BIT` is 0 for `arm64_32`  
  (some of these values are chosen, see [`TargetConditionals.h`](#targetconditionalsh)).
- The symbol directory of xnu's system call maps (`libsyscall/Platforms/<name>`) is `iPhoneOS` for the  
  devices (watchOS: Libsyscall's  
  `MAP_PLATFORM`; visionOS: chosen), `MacOSX` for the simulators (they run on macOS; chosen, `MAP_PLATFORM` has no entry  
  for them). The iOS device SDK uses it too now (three  
  more aliases, `___fstatx64_np`, `___lstatx64_np`,  
  `___statx64_np`).
- Functions that watchOS prohibits (`system`, `fork`,  
  `exec*`) or visionOS lacks (`pthread_jit_write_freeze_callbacks_np`) are errors in the headers but  
  stay in `libSystem.B.tbd`.
- [`mach_vm_*`](#mach_vm_-on-ios-tvos-watchos-and-visionos): as for iOS.
- The libc++ symbols of `arm64_32` are derived from the `arm64` list of LLVM ("Symbols of libc++ and libc++abi").

The architectures are the standard ones of swift-build: [`watchOSDevice.xcspec`](https://github.com/swiftlang/swift-build/blob/470c28f62e2eb396eda7c1c57faaa8566c0ba293/Sources/SWBApplePlatform/Specs/watchOSDevice.xcspec#L41-L50)  
(`arm64`, `armv7k`, `arm64_32`), [`watchOSSimulator.xcspec`](https://github.com/swiftlang/swift-build/blob/470c28f62e2eb396eda7c1c57faaa8566c0ba293/Sources/SWBApplePlatform/Specs/watchOSSimulator.xcspec#L31-L32) (`arm64`, `x86_64`),  
[`xrOSDevice.xcspec`](https://github.com/swiftlang/swift-build/blob/470c28f62e2eb396eda7c1c57faaa8566c0ba293/Sources/SWBApplePlatform/Specs/xrOSDevice.xcspec#L23-L24) (`arm64`) and  
[`xrOSSimulator.xcspec`](https://github.com/swiftlang/swift-build/blob/470c28f62e2eb396eda7c1c57faaa8566c0ba293/Sources/SWBApplePlatform/Specs/xrOSSimulator.xcspec#L23-L24) (`arm64`, `x86_64`).

**Chosen by the generator:**

- The release: the macOS manifests and the version number of macOS (26.5), as for iOS;  
  the watchOS and visionOS versions of `data/availability-extra.dsl` for 26.5 are 26.5 as well.
- The lowest deployment targets: watchOS 7.0 (Clang, built 23.1.6, raises an `arm64` watchOS simulator target below  
  7.0 to 7.0 by itself  
  and accepts `arm64_32` from 5.0 on; the lowest of the SDK is the one that is valid for every architecture),  
  visionOS 1.0 (the first release in the DSL).
- The scan target of the symbol lists: watchOS 10.0 and visionOS 1.0 (the versions of the DSL group of macOS 14.0).
- xrOS uses Libc's `Platforms/iphoneos` (Libc has no `xros` directory) and xnu's `iPhoneOS` syscall maps.
- `ProductName` `watchOS` and `visionOS`; SDK directories  
  `WatchOS26.5.sdk`, `WatchSimulator26.5.sdk`, `XROS26.5.sdk`, `XRSimulator26.5.sdk`.
- The libraries of the core SDK are taken as present on these platforms with the symbols of the macOS scan (the same  
  limit as iOS).

**Not in the Open SDK:** frameworks and the libraries of the full SDK.

**Checks:** `tests/platform-check.sh --platform watchos|watchsimulator|xros|xrsimulator`: C,  
C++ and Objective-C programs link, the load command  
`LC_BUILD_VERSION` has the platform 4, 9, 11 or 12, the CPU type is `ARM64_32` for the watch device,  
a prohibited function is an error.  
`ld64.lld` of LLVM 23.1.6 crashes on the Objective-C program for `arm64_32`;  
ld64 of cctools-port links it (`--ld-arm64_32`).

---

### iPhoneOS 10.3 SDK (armv7, armv7s, arm64) and `armv7k`

**Files:**

- `make-open-sdk.sh` (`--ios-version`), `lib/common.sh` (`set_platform`),  
  `lib/stubs.sh` (`stubs_cut`, `stubs_cut_newer`), `lib/cxx.sh` (`cxx_cut`)
- `helpers/cut_syms.py`, `helpers/libsystem_syms.py` (`--newer-out`),  
  `helpers/cxx_syms.py`, `helpers/cxx_derived_syms.py`, `helpers/write_csu_objects.py` (`--ios`), `helpers/write_tbd.py`
- `data/symbols/compiler-rt-arm.txt`, `data/symbols/libunwind-sjlj.txt`,  
  `data/symbols/ios-introduced.txt`, `data/symbols/ios-cxx-introduced.txt`, `data/ios-projects.txt`

**Sources:**

- The headers, the projects and the system call maps of macOS 26.5 (`data/manifests/macos-265.txt`), with  
  [xnu](https://github.com/apple-oss-distributions/xnu/tree/xnu-12377.121.6)  
  `libsyscall/Platforms/iPhoneOS/arm/syscall.map`
- [apple-oss Csu](https://github.com/apple-oss-distributions/Csu/tree/Csu-85):  
  `start.s`, `crt.c` and the rule `crt1.v4.o` of its Makefile (`crt1.3.1.o`)
- [LLVM](https://github.com/llvm/llvm-project/tree/llvmorg-21.1.8):  
  `compiler-rt/lib/builtins/apple_versioning.c` and `Darwin-excludes/ios6-armv7.txt`  
  (compiler-rt of libSystem), `gcc_personality_v0.c`;  
  `libcxxabi/lib/*.exp` (with `personality-sjlj.exp`); `clang/include/clang/Basic/AlignedAllocation.h`,  
  `clang/lib/Basic/Targets/OSTargets.h` (`thread_local` of 32-bit iOS from 9.0, `tests/programs/ios_features.cpp`);  
  `llvm/lib/Object/MachOUniversalWriter.cpp` (ARM slices of a fat file are aligned to 2^14, `helpers/write_csu_objects.py`)
- [LLVM 4.0.0](https://github.com/llvm/llvm-project/tree/llvmorg-4.0.0): the ABI list of libc++, and `libcxxabi/`, `libcxx/lib/libc++abi*.exp` and  
  `clang/lib/CodeGen/ItaniumCXXABI.cpp` (the names of libc++abi that are left out, below)
- [xnu](https://github.com/apple-oss-distributions/xnu/blob/xnu-12377.121.6/osfmk/mach/machine.h): `osfmk/mach/machine.h` (the CPU numbers in `tests/sdk-check.py`)
- [libplatform-375.120.2](https://github.com/apple-oss-distributions/libplatform/blob/libplatform-375.120.2/include/setjmp.h): `include/setjmp.h`  
  (the size of `jmp_buf`, `tests/programs/ios_ilp32.c`)
- [LLVM 17.0.6](https://github.com/llvm/llvm-project/blob/llvmorg-17.0.6/libcxx/include/__availability):  
  `libcxx/include/__availability`  
  (the iOS versions of `bad_optional_access`, `bad_variant_access`, `bad_any_cast`)
- [LLVM 4.0.0](https://github.com/llvm/llvm-project/blob/llvmorg-4.0.0/libcxx/lib/abi/x86_64-apple-darwin16.0.0.abilist):  
  the ABI list of macOS 10.12 ("Symbols of libc++ and libc++abi")
- apple-oss objc4-951.7: `runtime/objc-abi.h`, `objc-internal.h`, `runtime.h` (`OBJC_AVAILABLE`)
- [libunwind-35.3](https://github.com/apple-oss-distributions/libunwind/tree/libunwind-35.3): `src/Unwind-sjlj.c`
- [swift-build](https://github.com/swiftlang/swift-build), the build system of Xcode:  
  `Sources/SWBApplePlatform/Specs/watchOSDevice.xcspec` of the branches  
  [`release/6.3`](https://github.com/swiftlang/swift-build/blob/470c28f62e2eb396eda7c1c57faaa8566c0ba293/Sources/SWBApplePlatform/Specs/watchOSDevice.xcspec) (Swift 6.3) and  
  [`release/6.4.x`](https://github.com/swiftlang/swift-build/blob/18fc2e926f150cbb108e3c6d40e8e81529f7eaba/Sources/SWBApplePlatform/Specs/watchOSDevice.xcspec) (Swift 6.4)
- Apple's [Xcode system requirements](https://developer.apple.com/xcode/system-requirements): Xcode 26.5 has Swift 6.3, Xcode 27 Swift 6.4

**What it is:** `--platform iphoneos --core --ios-version 10.3` makes `iPhoneOS10.3.sdk` for `armv7`, `armv7s` and `arm64`.  
Only the symbol  
lists, the version in the settings and the architectures are those of iOS 10.3:  
the headers and the sources are those of macOS 26.5.  

**`armv7k` in the watchOS SDK:** `release/6.3` of swift-build has `armv7k` in the standard architectures  
(`arm64`, `armv7k`, `arm64_32`), for deployment targets below 9 (`DeploymentTargetRange`). `release/6.4.x`  
marks it with `DeprecatedError = YES`, which is an error in a build. The commit that added this,  
[b9a86027](https://github.com/swiftlang/swift-build/commit/b9a86027a0db392429180a7f87b35f26aee478aa), has the title "Xcode 27 architecture and  
deployment target updates." The generator's rule that follows from swift-build: the SDKs of watchOS 26.x have `armv7k`, and  
one of 27 or later must not have it. No source says which SDKs have libraries for which architecture.

**Symbol lists of 10.3:**

- The scan of the headers uses the targets `armv7-apple-ios10.3` and `arm64-apple-ios10.3`. A function that a header marks as introduced after  
  10.3 is left out, with its  
  `$` variants and the system call stubs (`___name`) of the same name (`cut_syms.py`). The functions of `libobjc`  
  that the runtime headers of objc4  
  mark as newer are in `data/symbols/ios-introduced.txt`.
- Other names that came later are in the same file, each with its source: private headers of dyld, libdispatch and  
  libplatform, Clang's rule for thread-local variables, and names that the list for macOS has only from a later  
  release on (`_sysdir_*`, `____chkstk_darwin`, `___chkstk_darwin`, `__availability_version_check`; they get the iOS release  
  of that year, chosen by the generator).  
  `____chkstk_darwin` is not in the lists for 32-bit ARM: `pthread_asm.s` of libpthread does not define it there.
- `__dyld_find_unwind_sections` is left out for the architectures with SjLj exceptions (`armv6`, `armv7`, `armv7s`):  
  [`libdyldGlue.cpp`](https://github.com/apple-oss-distributions/dyld/blob/dyld-1378/libdyld/libdyldGlue.cpp#L497-L503) defines it  
  only `#if !__USING_SJLJ_EXCEPTIONS__`.
- **A name without an availability annotation is kept.** Nothing public says when it came.  
  Some may be newer than iOS 10.3  
  (`___ulock_wait2`, for example: [`bsd/kern/syscalls.master`](https://github.com/apple-oss-distributions/xnu/blob/xnu-12377.121.6/bsd/kern/syscalls.master#L856)  
  of xnu-12377.121.6 defines call 544, `sys_ulock_wait2`, with `NO_SYSCALL_STUB`,  
  [`create-syscalls.pl`](https://github.com/apple-oss-distributions/xnu/blob/xnu-12377.121.6/libsyscall/xcodescripts/create-syscalls.pl) makes `___ulock_wait2` for it, and  
  [`bsd/sys/ulock.h`](https://github.com/apple-oss-distributions/xnu/blob/xnu-12377.121.6/bsd/sys/ulock.h) has no availability annotation),  
  so the list can have names that iOS 10.3  
  lacks; a program that uses one links and then fails to load there.
- `libc++`: the names of LLVM 21.1.8's lists that the ABI list of macOS 10.12 also has (LLVM 4.0.0, the time of iOS 10),  
  minus the newer names of `data/symbols/ios-cxx-introduced.txt`; no names of `libcxx-extra.txt`. It is an approximation  
  of the libc++ of iOS 10.3, not Apple's list. The headers check availability for the features that have annotations  
  (`std::filesystem`, `to_chars` of floating-point types, atomic waiting, aligned `new` are compile errors). They do not  
  annotate `std::bad_optional_access`, `bad_any_cast` and `bad_variant_access` (iOS 12): `optional::value()`, `any_cast`  
  and `std::get` of a `variant` compile and fail to link.
- `libc++abi` is not filtered by that list: its names come from the export lists of LLVM 21.1.8's libc++abi, minus those of  
  `ios-cxx-introduced.txt`; no typed `operator new`. `libc++` re-exports them. Of the names that the ABI list of LLVM 4.0.0  
  does not have, 8 are left out, as `libcxxabi` of `llvmorg-4.0.0` has them neither in its sources nor in its export lists:  
  `__cxa_call_terminate`, `__cxa_init_primary_exception` and the type information of `char8_t` (`__ZTIDu` and the like;  
  `EmitFundamentalRTTIDescriptors` of clang 4.0.0 does not have `char8_t`). The other 51 are kept; that iOS 10.3 had them  
  is an approximation:  
  `__ZTIDh`, `__ZTIN10__cxxabiv116__enum_type_infoE`, `__ZTIN10__cxxabiv116__shim_type_infoE`,  
  `__ZTIN10__cxxabiv117__array_type_infoE`, `__ZTIN10__cxxabiv117__class_type_infoE`,  
  `__ZTIN10__cxxabiv117__pbase_type_infoE`, `__ZTIN10__cxxabiv119__pointer_type_infoE`,  
  `__ZTIN10__cxxabiv120__function_type_infoE`, `__ZTIN10__cxxabiv120__si_class_type_infoE`,  
  `__ZTIN10__cxxabiv121__vmi_class_type_infoE`, `__ZTIN10__cxxabiv123__fundamental_type_infoE`,  
  `__ZTIN10__cxxabiv129__pointer_to_member_type_infoE`, `__ZTIPDh`, `__ZTIPKDh`, `__ZTIPKg`, `__ZTIPKn`, `__ZTIPKo`,  
  `__ZTIPg`, `__ZTIPn`, `__ZTIPo`, `__ZTIg`, `__ZTIn`, `__ZTIo`, `__ZTSDh`, `__ZTSN10__cxxabiv116__shim_type_infoE`,  
  `__ZTSPDh`, `__ZTSPKDh`, `__ZTSPKg`, `__ZTSPKn`, `__ZTSPKo`, `__ZTSPg`, `__ZTSPn`, `__ZTSPo`, `__ZTSg`, `__ZTSn`,  
  `__ZTSo`, `__ZTVN10__cxxabiv116__shim_type_infoE`, `___cxa_allocate_dependent_exception`,  
  `___cxa_current_primary_exception`, `___cxa_decrement_exception_refcount`, `___cxa_deleted_virtual`,  
  `___cxa_free_dependent_exception`, `___cxa_increment_exception_refcount`, `___cxa_new_handler`,  
  `___cxa_rethrow_primary_exception`, `___cxa_terminate_handler`, `___cxa_throw_bad_array_new_length`,  
  `___cxa_uncaught_exception`, `___cxa_uncaught_exceptions`, `___cxa_unexpected_handler`, `___gxx_personality_sj0`
- The `_stret` math functions and `__sinpi`,  
  `__cospi` are in the list from iOS 7 on (`data/symbols/libsystem-extra.txt`); `__tanpi` and the  
  non-`_stret` `__sincospi`, which `<math.h>` declares, are left out for 32-bit ARM by choice: no public source says which  
  release has them. (LLVM 23.1.6 would call `__sincospi` there from iOS 7 on and calls that release a guess; 21.1.8 does not call it.)
- `__int128` helpers are left out. The builtins of compiler-rt are those that `apple_versioning.c` keeps in  
  libSystem of 32-bit ARM. That `armv7k` of the watch has the same ones is chosen.

**Exceptions:** `armv7` and `armv7s` unwind with setjmp and longjmp: libSystem has the `_Unwind_SjLj_*` functions of  
`Unwind-sjlj.c` and `___gcc_personality_sj0`, libc++abi `___gxx_personality_sj0`. `armv7k`  
uses DWARF (`___gxx_personality_v0`).

**`arm64`:** the names are those of the 26.5 SDK, cut at 10.3 like those of `armv7`; for libc++ the ABI list of `arm64`  
(LLVM 21.1.8), cut with the list of LLVM 4.0.0. LLVM defaults `arm64` to iOS 7.0 (`llvm/lib/TargetParser/Triple.cpp`,  
[`getiOSVersion`](https://github.com/llvm/llvm-project/blob/llvmorg-21.1.8/llvm/lib/TargetParser/Triple.cpp)). There is no `arm64e`: the same file has it from iOS 14 on (`getMinimumSupportedOSVersion`).  
`arm64` unwinds with DWARF or compact unwind tables (`___gxx_personality_v0`).

**Startup object:** a 32-bit deployment target below iOS 6.0 needs `crt1.3.1.o` (Clang, `Darwin.cpp`,  
`addStartObjectFileArgs`), made from Csu-85  
with `clang -target armv7-apple-ios`. Csu is not in the manifest of macOS 26.5; `data/ios-projects.txt` pins it.

**`mach_vm_*`:** see [`mach_vm_*` on iOS, tvOS, watchOS and visionOS](#mach_vm_-on-ios-tvos-watchos-and-visionos).

**Chosen by the generator:** the lowest deployment target 5.0; `Version` and `DefaultDeploymentTarget` 10.3 and  
`MaximumDeploymentTarget` 10.3.99; the display name says that the headers are those of iOS 26.5; that libSystem has  
`__Unwind_GetDataRelBase` and `__Unwind_GetTextRelBase` with the other 14 `_Unwind_SjLj_*` and `_Unwind_*` functions,  
although they have no `NOT_HERE_BEFORE_5_0` line; that libSystem has `___gcc_personality_sj0` (`Darwin-excludes/ios6-armv7.txt`  
leaves it out of compiler-rt without a reason for the single name); the iOS releases of `_sysdir_*`, `____chkstk_darwin`,  
`___chkstk_darwin` and `__availability_version_check`, taken from the macOS releases of the same year.

**Limits:**

- Headers of 26.5 declare functions and macros that the real 10.3 SDK does not have.  
  Code that decides by a macro (`UTIME_OMIT` for  
  `utimensat`) takes the newer path and then fails to link. `-Werror=unguarded-availability` shows calls  
  of newer functions.
- `ld64.lld` does not link `armv6`, `armv7`, `armv7s` or `armv7k`: use ld64 of cctools-port. `ld64.lld` of LLVM  
  23.1.6 also crashes on an  
  Objective-C program for `arm64_32`.

**Checks:** `tests/platform-check.sh` takes an iPhoneOS 10.3 SDK (`arm64` with the target 7.0) and checks `armv7k` of the watch SDK, with  
`--ld-armv7 LD` (and the like).

---

### iPhoneOS 4.2 SDK (armv6 and armv7)

`--platform iphoneos --core --ios-version 4.2` makes `iPhoneOS4.2.sdk` for `armv6` and `armv7`,  
in the way of the 10.3 SDK above.

**Further files and sources:**

- `data/libraries.txt`, `data/symbols/compiler-rt-arm.txt`,  
  `data/symbols/libunwind-sjlj.txt`, `data/symbols/ios-introduced.txt`
- [Clang](https://github.com/llvm/llvm-project/tree/llvmorg-21.1.8):  
  `clang/lib/Driver/ToolChains/Darwin.cpp` (`-lgcc_s.1` and `crt1.3.1.o`  
  below iOS 5.0; the comment in `getSupportedSanitizers` on the C++ library before iOS 5)
- [GCC](https://github.com/gcc-mirror/gcc/blob/releases/gcc-15.2.0/gcc/config/darwin.h):  
  `gcc/config/darwin.h` (`/usr/lib/libgcc_s.1`)
- `apple_versioning.c` (LLVM) and `Unwind-sjlj.c` (libunwind-35.3, `NOT_HERE_BEFORE_5_0`):  
  where the functions were before iOS 4.3 and 5.0
- apple-oss libstdcxx-104.1, `src/stdexcept.cc` (only for the condition on `_LIBCPPABI_VERSION`, below)

**`libgcc_s.1.tbd`:** the compiler helpers (`___divsi3`, ...), `___gcc_personality_sj0` and the `_Unwind_SjLj_*`  
functions are in  
`libgcc_s.1` here, not in libSystem. The  
[`Makefile`](https://github.com/apple-oss-distributions/libgcc/blob/libgcc-14.2/Makefile#L76-L87) of Apple's libgcc-14.2 links the library  
for iPhoneOS (`install-iPhoneOS`) with the install name `/usr/lib/libgcc_s.1.dylib`, compatibility version 1 and the list  
[`reexports.exp`](https://github.com/apple-oss-distributions/libgcc/blob/libgcc-14.2/reexports.exp). The stub has the 132 names of that list.

**`libstdc++` instead of libc++:** iOS had no C++11 library before 5.0 (Clang, `Darwin.cpp`). The SDK has the headers of  
[libstdcxx-53.4](https://github.com/apple-oss-distributions/libstdcxx/tree/libstdcxx-53.4) (GCC 4.2.1) and the link stub  
`libstdc++.6.0.9.tbd` with the links `libstdc++.6.tbd` and `libstdc++.tbd`.

- There is no `<cxxabi.h>`: iOS 4.2 has no libc++abi, the project does not have the header, and no header of 53.4  
  includes it. That of libc++abi defines `_LIBCPPABI_VERSION`, with which  
  [`src/stdexcept.cc`](https://github.com/apple-oss-distributions/libstdcxx/blob/libstdcxx-104.1/src/stdexcept.cc) of libstdcxx-104.1  
  leaves out the destructors and `what()` of `logic_error` and `runtime_error` (that of 53.4 always defines them).
- The symbols are those of [`exports/libstdcxx-armv6.exp`](https://github.com/apple-oss-distributions/libstdcxx/blob/libstdcxx-53.4/exports/libstdcxx-armv6.exp) and  
  [`exports/libstdcxx-armv7.exp`](https://github.com/apple-oss-distributions/libstdcxx/blob/libstdcxx-53.4/exports/libstdcxx-armv7.exp), which have the same names: the  
  [Xcode project](https://github.com/apple-oss-distributions/libstdcxx/blob/libstdcxx-53.4/libstdcxx.xcodeproj/project.pbxproj) takes `exports/libstdcxx-$(CURRENT_ARCH).exp`, and its  
  Debug configuration lists `armv6` in `ARCHS`. The lists have the C++ ABI functions (`___cxa_throw`, ...) and `___gxx_personality_sj0`.
- iOS 4.2 had libstdcxx-39: [distribution-iOS](https://github.com/apple-oss-distributions/distribution-iOS/blob/ios-42/release.json),  
  tag `ios-42`. The install name and the versions of the stub are those of  
  [libstdcxx-39](https://github.com/apple-oss-distributions/libstdcxx/tree/libstdcxx-39): `/usr/lib/libstdc++.6.dylib` (`Makefile`), current  
  version 7.9 and compatibility version 7 (`libtool_VERSION=6:9:0` in `configure.ac`, converted by `ltmain.sh`).
- The headers and the lists are those of 53.4 (chosen), as 39 has no export lists per architecture. 53.4 is the newest tag  
  with lists of their own for `armv6` and `armv7`: the projects of 56 and later take `libstdcxx-iOS.exp` (`BASE_ARCH_armv6 = iOS`). The list of 104.1  
  has 7 more destructors (`__ZNSt11range_errorD2Ev`, ...) and 2 fewer `_M_findIc` instantiations. Programs get the destructors  
  from the headers; `tests/programs/ios_cxx98.cpp` derives from these classes.
- The eight `operator new` and `delete` are weak (`__attribute__((__weak__))` in `src/new_op*.cc` and `src/del_op*.cc`  
  of 53.4).
- `data/ios-projects.txt` pins the project, as the manifest of macOS 26.5 does not have it.
- More on the project: [libstdc++ (GCC 4.2.1)](#libstdc-gcc-421).

**Symbol lists:** as for 10.3, cut at 4.2. Functions of `libobjc` that the headers of objc4 mark as newer,  
among them those of ARC  
(iOS 5.0), are left out. A name without an availability annotation is kept,  
so the lists have names that iOS 4.2 did not have.  
ARC and `@autoreleasepool` need `libarclite` and Foundation on this target; the SDK has neither.

**`mach_vm_*`:** see [`mach_vm_*` on iOS, tvOS, watchOS and visionOS](#mach_vm_-on-ios-tvos-watchos-and-visionos).

**Chosen by the generator:** the lowest and the default deployment target 4.2; `Version` 4.2 and  
`MaximumDeploymentTarget` 4.2.99; that `libgcc_s.1` of iOS 4.2 has the names of libgcc-14.2 (iOS 4.2 itself is not  
named there); its current version 1, the lowest possible one.

The `__atomic_*` helpers are left out: `apple_versioning.c` hides them up to iOS 6.1 (`NOT_HERE_IN_10_8_AND_EARLIER`).

**`SDKSettings.json`:** Clang compiles `--target=armv6-apple-ios4.2` for `armv6k`, and Clang 23 warns  
(`-Wincompatible-sysroot`) when the SDK does not name that architecture. `SupportedTargets` therefore has a  
second entry, `iphoneos-armv6k`; the SDK has no `armv6k` libraries of its own.  
Sources: [Clang](https://github.com/llvm/llvm-project/tree/llvmorg-23.1.6) `clang/lib/Driver/ToolChains/Darwin.cpp`  
(`VerifyTripleForSDK`) and `clang/lib/Basic/DarwinSDKInfo.cpp`. The name of the entry is chosen by the generator.

**Checks:** `tests/platform-check.sh` takes the SDK with `--ld-armv6 LD` and `--ld-armv7 LD`.

---

### AppleTVOS and AppleTVSimulator SDKs (experimental)

**Files:**

- `make-open-sdk.sh` (`--platform appletvos|appletvsimulator`), `lib/common.sh` (`set_platform`, `plat_target`),  
  `lib/meta.sh` (`meta_ios_settings`), `lib/headers.sh`
- `helpers/write_tbd.py` (`--os`), `helpers/clang_scan.py` (`PLATFORMS`)
- `data/headers-embedded/usr/include/TargetConditionals.h`

**Sources:**

- [xnu](https://github.com/apple-oss-distributions/xnu/tree/xnu-12377.121.6):  
  `bsd/sys/cdefs.h` (`XNU_PLATFORM_AppleTVOS`, `XNU_PLATFORM_AppleTVSimulator`),  
  `makedefs/MakeInc.def`, `libsyscall/Libsyscall.xcodeproj/project.pbxproj` (`MAP_PLATFORM_appletvos = iPhoneOS`)
- [apple-oss Libc](https://github.com/apple-oss-distributions/Libc/tree/Libc-1752.120.2): `Platforms/appletvos`
- [AvailabilityVersions](https://github.com/apple-oss-distributions/AvailabilityVersions/tree/AvailabilityVersions-157.2):  
  `availability.dsl` (the tvOS versions up to 17.3), `data/availability-extra.dsl` (26.x, with its sources)
- Apple's [Xcode system requirements](https://developer.apple.com/xcode/system-requirements): Xcode 26.5 has the tvOS 26.5 SDK
- [Clang](https://github.com/llvm/llvm-project/tree/llvmorg-21.1.8): the triples  
  `arm64-apple-tvos`, `-tvos-simulator`,  
  `clang/lib/Basic/Targets/OSTargets.cpp` (`__ENVIRONMENT_TV_OS_VERSION_MIN_REQUIRED__`, not the iPhone macro),  
  `clang/lib/Basic/DarwinSDKInfo.cpp` (the SDK names `appletvos`, `appletvsimulator`; `VersionMap.iOS_<os>`),  
  `clang/lib/Sema/SemaDeclAttr.cpp` (tvOS and watchOS availability taken from that of iOS through the map)
- [LLVM TextAPI](https://github.com/llvm/llvm-project/tree/llvmorg-21.1.8):  
  `llvm/include/llvm/BinaryFormat/MachO.def`, `llvm/include/llvm/TextAPI/Architecture.def` and `llvm/lib/TextAPI/Target.cpp`  
  (the `.tbd` targets `arm64-tvos`, ...)

**Details:**

The tvOS SDKs are made like the iOS SDKs: the same projects, the header scripts get the platform,  
the symbol scans use a target of  
tvOS 17.0, and the `.tbd` files get the targets `arm64-tvos`, `x86_64-tvos-simulator` and `arm64-tvos-simulator`.
- `TargetConditionals.h`: `TARGET_OS_TV` and `TARGET_OS_IPHONE` are 1, `TARGET_OS_IOS` is 0.  
  Clang does not define the  
  iPhone version macro for tvOS, so the header tests `__ENVIRONMENT_TV_OS_VERSION_MIN_REQUIRED__`  
  (the values are those of Clang's `TargetOSMacros.def`, see [`TargetConditionals.h`](#targetconditionalsh)).
- `SDKSettings.json` of tvOS and watchOS has `VersionMap.iOS_tvOS` or `VersionMap.iOS_watchOS`,  
  the pairs of the groups of the DSL.
- The system call maps of xnu are those of `iPhoneOS` for the device (`MAP_PLATFORM`), of `MacOSX` for the simulator  
  (chosen, `MAP_PLATFORM` has no entry for it).
- Functions that tvOS prohibits (`system`, `fork`, `exec*`) are errors in the headers but stay in `libSystem.B.tbd`.

The architectures are the standard ones of swift-build: [`tvOSDevice.xcspec`](https://github.com/swiftlang/swift-build/blob/470c28f62e2eb396eda7c1c57faaa8566c0ba293/Sources/SWBApplePlatform/Specs/tvOSDevice.xcspec#L23-L24)  
(`arm64`) and [`tvOSSimulator.xcspec`](https://github.com/swiftlang/swift-build/blob/470c28f62e2eb396eda7c1c57faaa8566c0ba293/Sources/SWBApplePlatform/Specs/tvOSSimulator.xcspec#L23-L24) (`arm64`, `x86_64`).

**`mach_vm_*`:** see [`mach_vm_*` on iOS, tvOS, watchOS and visionOS](#mach_vm_-on-ios-tvos-watchos-and-visionos).

**Chosen by the generator:**

- The lowest deployment target 13.0, the scan target tvOS 17.0, `ProductName` `tvOS` of `SystemVersion.plist`.

**Not in the Open SDK:** frameworks and the libraries of the full SDK.

---

### `SystemVersion.plist`, the releases

**Files:**

- `data/releases.txt`
- `lib/meta.sh`

**Source:**

- [AppleDB](https://appledb.dev): the page `appledb.dev/firmware/macOS/<build>.html` of each release

**Details:**

- `ProductVersion` is the macOS release of the Open SDK (`--macos`), `ProductName` is `macOS`.
- The other platforms have the builds of `data/platform-builds.txt`. For 26.5 they come from Apple's release pages:  
  [iOS](https://developer.apple.com/news/releases/release-20260511a/) `23F77`,  
  [tvOS](https://developer.apple.com/news/releases/release-20260511d/) `23L471`,  
  [watchOS](https://developer.apple.com/news/releases/release-20260511f/) `23T570`,  
  [visionOS](https://developer.apple.com/news/releases/release-20260511e/) `23O471`.  
  For 26.0 they come from the files of  
  [AppleDB](https://github.com/littlebyteorg/appledb/tree/5b106bfccb624f8920bef29e57cb53cefdcf5f36/osFiles): `23A341`, `23J353`, `23R352`, `23M336`.
- `ProductBuildVersion` is empty for the simulators and for iOS 10.3 and 4.2 (chosen: these SDKs are made from the sources  
  of macOS 26.x).
- `ProductBuildVersion` is the public build of the release where `data/releases.txt` names one, else empty  
  (`OPEN_SDK_BUILD_VERSION` sets another value). The build is that of AppleDB for the release (x.y, as the manifests are pinned):
  - macOS 10.9, 10.10, 10.11: `13F34` (10.9.5), `14F27` (10.10.5), `15G31` (10.11.6), from the files of  
    [AppleDB](https://github.com/littlebyteorg/appledb/tree/5b106bfccb624f8920bef29e57cb53cefdcf5f36/osFiles/macOS)
  - macOS 10.12: `16G29` (AppleDB, "macOS 10.12.6 (16G29)": the release of the tag `macos-10126`)
  - macOS 10.13: `17G65` (AppleDB, "macOS 10.13.6 (17G65)": the release of the tag `macos-10136`)
  - macOS 10.14: `18G84` (AppleDB, "macOS 10.14.6 (18G84)")
  - macOS 10.15: `19G73` (AppleDB, "macOS 10.15.6 (19G73)")
  - macOS 11.3: `20E232`
  - macOS 12.3: `21E230`
  - macOS 13.3: `22E252`
  - macOS 14.3: `23D56`, released on 2024-01-22
  - macOS 15.5: `24F74`
  - macOS 26.0: `25A354`
  - macOS 26.5: `25F71`, released on 2026-05-11

**Chosen by the generator:** the releases, their default libc++, the variants (full and core, or core only), the lowest deployment target  
(`min-target`, [details](#supportedtargetsmacosxminimumdeploymenttarget)) and the architectures per release (`i386,x86_64` for macOS 10.9 to 10.13,  
as "the macOS 10.14 SDK no longer contains support for compiling 32-bit applications",  
[Xcode 10 release notes](https://developer.apple.com/documentation/xcode-release-notes/xcode-10-release-notes);  
x86_64 for 10.14 and 10.15; `x86_64,arm64` from macOS 11.0) are choices of the generator.

---

### `availability-extra.dsl`

**Files:**

- `data/availability-extra.dsl` (its comment has the details)

**Sources:**

- [AvailabilityVersions-138.7](https://github.com/apple-oss-distributions/AvailabilityVersions/tree/AvailabilityVersions-138.7): [`availability.dsl`](https://github.com/apple-oss-distributions/AvailabilityVersions/blob/AvailabilityVersions-138.7/availability.dsl)
- [Xcode Support](https://developer.apple.com/support/xcode/): the SDK versions of Xcode 15.4, 16 to 16.4 and 26 to 26.5
- Apple's [security releases](https://support.apple.com/en-us/100100): the releases whose SDK no Xcode has  
  (macOS 14.6, 14.7, 15.3, 15.6, 15.7 and 26.3)
- [LLVM](https://github.com/llvm/llvm-project/tree/llvmorg-21.1.8) 21.1.8: [`llvm/lib/TargetParser/Triple.cpp`](https://github.com/llvm/llvm-project/blob/llvmorg-21.1.8/llvm/lib/TargetParser/Triple.cpp)

**Details:**

The macOS releases after 14.3, the last one that the public tags of AvailabilityVersions list, in the syntax of its DSL;  
only version numbers. They give the macros of `Availability.h` for the newer releases (`__MAC_15_0`, ...).
- macOS 14.4 to 15.0 and visionOS 1.1 and 2.0: the lines of `availability.dsl` behind `#ifndef __OPENSOURCE__`.
- Which iOS, tvOS, watchOS and visionOS release came with a macOS release: Xcode Support and the security releases.
- DriverKit: Xcode Support. It names none for the releases without an SDK, and 25.1 for the SDK of macOS 26.2.
- macOS 16.0, iOS and tvOS 19.0, watchOS 12.0, visionOS 3.0 (the numbers before the year-based 26):  
  `Triple.cpp` (`getCanonicalVersionForOS`, `getiOSVersion`).

**Not in the Open SDK:** bridgeOS lines after 14.3 and the `set` lines (dyld version sets). `availability.dsl` has them  
behind `#ifndef __OPENSOURCE__` for macOS 14.4 and 15.0 (bridgeOS 8.4 and 9.0), but no public source has the later ones.

**Chosen by the generator:**

- DriverKit of macOS 14.6, 15.3, 15.6, 26.2 and 26.3: 23.6, 24.3, 24.6, 25.2 and 25.3, the Darwin version of the release,  
  as in Apple's DSL up to macOS 14.3. "Xcode Support" does not name them (for the SDK of macOS 26.2 it gives 25.1).
- macOS 14.7 and 15.7 have no DriverKit line.

---

### Manifests

**Files:**

- `data/manifests/`
- `tools/manifest.py`

**Sources:**

- [distribution-macOS](https://github.com/apple-oss-distributions/distribution-macOS) `release.json` (also of the earlier point releases of macOS 10.9 to 10.15: `os-x-109` ... `os-x-1095`, `macos-1012` ... `macos-10156`, and of `macos-132`, `macos-134` and `macos-135`)
- [libpcap](https://github.com/apple-oss-distributions/libpcap): its tags (`git ls-remote`)
- [mDNSResponder](https://github.com/apple-oss-distributions/mDNSResponder/tree/mDNSResponder-1790.80.10) 1790.80.10: [`mDNSShared/dns_sd.h`](https://github.com/apple-oss-distributions/mDNSResponder/blob/mDNSResponder-1790.80.10/mDNSShared/dns_sd.h);
  [1807.101.2](https://github.com/apple-oss-distributions/mDNSResponder/tree/mDNSResponder-1807.101.2), [1807.121.1](https://github.com/apple-oss-distributions/mDNSResponder/tree/mDNSResponder-1807.121.1), [1807.140.16](https://github.com/apple-oss-distributions/mDNSResponder/tree/mDNSResponder-1807.140.16) (without it)
- `git ls-remote` of the projects
- [Xcode](https://en.wikipedia.org/wiki/Xcode) (Wikipedia): the table of the SDK that each Xcode shipped
- the archived release pages of opensource.apple.com (the web.archive.org copy of 2020 to 2021), allowed as a source for this by the rules of the project (AGENTS.md):    
  [os-x-1095](https://web.archive.org/web/2020/https://opensource.apple.com/release/os-x-1095.html), [os-x-10105](https://web.archive.org/web/2020/https://opensource.apple.com/release/os-x-10105.html), [os-x-10116](https://web.archive.org/web/2020/https://opensource.apple.com/release/os-x-10116.html), [macos-10126](https://web.archive.org/web/2020/https://opensource.apple.com/release/macos-10126.html), [macos-10136](https://web.archive.org/web/2020/https://opensource.apple.com/release/macos-10136.html), [macos-10146](https://web.archive.org/web/2020/https://opensource.apple.com/release/macos-10146.html), [macos-10156](https://web.archive.org/web/2020/https://opensource.apple.com/release/macos-10156.html)
- the archived developer-tools pages of opensource.apple.com, of an Xcode of each release's time:  
  [developer-tools-64](https://web.archive.org/web/2020/https://opensource.apple.com/release/developer-tools-64.html), [developer-tools-73](https://web.archive.org/web/2020/https://opensource.apple.com/release/developer-tools-73.html), [developer-tools-83](https://web.archive.org/web/2020/https://opensource.apple.com/release/developer-tools-83.html), [developer-tools-94](https://web.archive.org/web/2020/https://opensource.apple.com/release/developer-tools-94.html), [developer-tools-102](https://web.archive.org/web/2020/https://opensource.apple.com/release/developer-tools-102.html), [developer-tools-120](https://web.archive.org/web/2020/https://opensource.apple.com/release/developer-tools-120.html)

**Details:**

The tag and commit of every project for each macOS release (`tools/manifest.py`).
The `sqlite` and `xz` lines are the same in every manifest; `--new` copies them. The core-only releases (macOS 10.9 to 10.13) list only the
projects that the core SDK uses (and Csu, see [Startup objects](#startup-objects-csu)); the others are for the libraries and frameworks of the full SDK.

macOS 11.3 to 13.3 take `release.json` of their tag (`macos-113`, `macos-123`, `macos-133`); a project that it does not list is `fixed`
with the tag of the manifest of 14.3 (CF, CarbonHeaders, launchd, Libm, cctools, developer_cmds, IOUSBFamily, IOSerialFamily, and
libpcap of 11.3, objc4 of 11.3, libunwind of 12.3 and 13.3). These tags can be newer than the release: `libpcap-131` of 11.3 declares
the functions of libpcap 1.10 (`PCAP_AVAILABLE_1_10`, macOS 12.1).
- `pinned`: mDNSResponder of macOS 13.3 is `mDNSResponder-1790.80.10`, the tag of `release.json` of macOS 13.2 (`macos-132`):
  the tags of macOS 13.3, 13.4 and 13.5 (`mDNSResponder-1807.101.2`, `1807.121.1`, `1807.140.16`) have no `mDNSShared/dns_sd.h`.
  Chosen by the generator: the tag of the release before, so that `dns_sd.h` has nothing newer than 13.3.

The releases of macOS 10.9 to 10.15 take the newest point release (10.9.5, 10.10.5, 10.11.6, 10.12.6, 10.13.6, 10.14.6, 10.15.6). A project gets its tag
from the first of these that has it (the column `origin` of the manifest):
- `release`: `release.json` of the tag of the point release in distribution-macOS (`os-x-1095`, `os-x-10105`, `os-x-10116`, `macos-10126`,
  `macos-10136`, `macos-10146`, `macos-10156`).
- `devtools`: cctools and developer_cmds, which `release.json` does not list, from the developer-tools page of the last Xcode that shipped the SDK  
  of the release and whose page is archived (the Xcode table of Wikipedia names the SDK of each Xcode): for macOS 10.11 to 10.13 Xcode 7.3, 8.3 and 9.4  
  (not their point releases 7.3.1, 8.3.3 and 9.4.1). The page of Xcode 10.3 and 11.7 is not archived, so macOS 10.14 uses the page  
  of Xcode 10.2 and macOS 10.15 that of Xcode 12.0, which also shipped the SDK of 10.15.6. So cctools and developer_cmds of macOS 10.14 are those of  
  Xcode 10.2 (`cctools-927.0.2`, `developer_cmds-66`) and of macOS 10.15 those of Xcode 12.0 (`cctools-973.0.1`, `developer_cmds-66`).  
  Chosen by the generator: the page of the last such Xcode.
- `earlier`: `release.json` of an earlier point release (for example Libc of macOS 10.11, which `release.json` of 10.11.6 lacks:  
  `Libc-1082.50.1`, libmalloc of macOS 10.14).  
  The release pages name some versions "(coming soon!)" that were never published (there is no such tag): `Libc-1082.60.1` on the page of 10.11.6,  
  `libmalloc-23.10.1` and `libpthread-53.1.4` on that of 10.9.5, `libmalloc-166.270.1` on that of 10.14.6.
- `page`: the archived release page (none was needed: every project that the page has is in `release.json` too).
- `first`: the first tag that was ever published of a project that the release has no tag of: libplatform (`libplatform-126.1.2`, macOS 10.12) for macOS 10.9
  to 10.11, libmalloc (`libmalloc-53.1.1`, macOS 10.10) and libpthread (`libpthread-105.1.4`, macOS 10.10) for macOS 10.9 (no published tag of the release). Their headers (`setjmp.h`,
  `ucontext.h`, `libkern/OSAtomic.h`, `pthread.h`, `malloc/malloc.h`) are newer than those of the release.
- `fixed`: the tag of the manifest of macOS 11.3 (for Libm also the last published tag): Libm (`Libm-2026`, the only tag after `Libm-315`),
  bootstrap_cmds (`bootstrap_cmds-121.100.1`) for macOS 10.9 and 10.11 (it only makes the host tool `mig`), and AvailabilityVersions
  (`AvailabilityVersions-138.7`): the tag of every release page (6, 9.20.1, 22.40.2, 26.50.4, 32.60.1, 33.200.7, 45.11) has no DSL, only a Perl script
  and a fixed header that the generator cannot read (`tools/manifest.py` keeps 138.7 before tag 135), so the headers `Availability*.h`, `os/availability.h` and the script `availability.pl` come from
  the DSL of 138.7, cut after the release (and the `Availability*.h` headers: xnu's copies of the period do not work, see Headers of the Open SDK).
The full SDKs of macOS 10.14 and 10.15 have the projects of the full SDK too (the names of the manifest of macOS 14.3, `--base`);  
the projects of the core SDK keep their tags. The entries that are not `release`:
- `earlier`: libpcap of macOS 10.14, `libpcap-67` from the `release.json` of macOS 10.12.3 (`macos-10123`), the last one that lists libpcap  
  before macOS 10.15 (those of 10.12.4 to 10.14.6 do not). The release page of 10.14.6 names `libpcap-79.250.1`, and the project has no such tag.  
  IOSerialFamily of macOS 10.14: `IOSerialFamily-93.200.2` from the `release.json` of 10.14.5.
- `fixed` (the tags of the manifest of macOS 14.3): CF (`CF-1153.18`, with the additions of `data/CF/`), CarbonHeaders (`CarbonHeaders-18.1`),  
  IOUSBFamily (`IOUSBFamily-560.4.2`), launchd (`launchd-842.92.1`) and IOSerialFamily of macOS 10.15 (`IOSerialFamily-93.200.2`).

The `fixed` and `first` tags are newer than the release: the release has no tag of the project, so the stubs of Libm (`libm_Intel.a.exp` of
`Libm-2026`) and the headers of these projects can have names that the release did not have yet. The same holds for the
compiler-rt names of libSystem (`data/symbols/compiler-rt.txt`, from LLVM).

Every entry of every manifest was compared with its release page and its developer-tools page. The differences are the entries listed above
(`fixed`, `first`, `earlier`) and AvailabilityVersions; the other entries are the same. The tag of bootstrap_cmds of macOS 10.13 is
`bootstrap_cmds-98` (`release.json` and the release page), the developer-tools page of Xcode 9.4 says `bootstrap_cmds-96.20.2`: `release.json` wins.

Places that an earlier point-release page of opensource.apple.com could correct (it was not used: the rules of the project allow only the page of the last point  
release, AGENTS.md): Libc of macOS 10.11 (the page of 10.11.6 names no published tag), libplatform of macOS 10.10 and 10.11, libmalloc of macOS 10.14, bootstrap_cmds of macOS 10.9
and 10.11. For every one of them a tag of an earlier release.json is used, or the first published one.

<br>

## Keys of SDKSettings.json

Clang and OSXCross read these keys:

| Key | Value and its source |
|---|---|
| `CanonicalName` | `macosx` and the version of the Open SDK. |
| `DisplayName` | Free text that this generator chooses: `macOS <version> (open source SDK)`. |
| `Version` | The macOS release of the Open SDK (the option `--macos`). |
| `DefaultDeploymentTarget` | The same as `Version`, as in LLVM's test inputs ([details](#defaultdeploymenttarget)) |
| `MaximumDeploymentTarget` | `<release>.99`, as in LLVM's test inputs ([details](#maximumdeploymenttarget)) |
| `VersionMap.macOS_iOSMac`, `VersionMap.iOSMac_macOS` | Mac Catalyst versions: Clang's minimum, AvailabilityVersions ([details](#versionmapmacos_iosmac-versionmapiosmac_macos)) |
| `SupportedTargets.macosx.Archs` | `arm64`, `arm64e`, `x86_64`, `x86_64h` ([details](#supportedtargetsmacosxarchs)) |
| `SupportedTargets.macosx.LLVMTargetTripleSys`, `.LLVMTargetTripleVendor` | `macos`, `apple` ([details](#supportedtargetsmacosxllvmtargettriplesys-llvmtargettriplevendor)) |
| `SupportedTargets.macosx.MinimumDeploymentTarget` | The lowest target of the Xcode that shipped the SDK: 10.6 to 11.0 ([details](#supportedtargetsmacosxminimumdeploymenttarget)) |
| `OpenSDKGeneratorCommit` | The commit of this generator; no Apple key, no program reads it ([details](#opensdkgeneratorcommit)) |

Of these, `OpenSDKGeneratorCommit` is read by no program; it is also in `SDKSettings.plist`.  
Clang reads further keys (`LLVMTargetTripleEnvironment`, `SystemPrefix`) only  
as optional; they are not in the file, which clang treats as empty. The keys of an  
SDK made by Apple that no program reads (`DefaultVariant`, `Variants`,  
`DeviceFamilies`, `IsBaseSDK`, `ValidDeploymentTargets` and others) are not  
in the file either.

## Details of the keys

### `DefaultDeploymentTarget`

**Files:**

- `lib/meta.sh`

**Sources:**

- [LLVM](https://github.com/llvm/llvm-project/tree/llvmorg-23.1.6) 23.1.6, test inputs: [`clang/test/Driver/Inputs/MacOSX10.15.sdk/SDKSettings.json`](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.6/clang/test/Driver/Inputs/MacOSX10.15.sdk/SDKSettings.json),  
  [`clang/test/Sema/Inputs/MacOSX11.0.sdk/SDKSettings.json`](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.6/clang/test/Sema/Inputs/MacOSX11.0.sdk/SDKSettings.json),  
  [`clang/test/Driver/Inputs/MacOSX15.0.sdk/SDKSettings.json`](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.6/clang/test/Driver/Inputs/MacOSX15.0.sdk/SDKSettings.json),  
  [`clang/test/Driver/Inputs/MacOSX15.1.sdk/SDKSettings.json`](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.6/clang/test/Driver/Inputs/MacOSX15.1.sdk/SDKSettings.json)
- LLVM commit [901817e3a9](https://github.com/llvm/llvm-project/commit/901817e3a9c037c14f67a909f10f10b6acab270b): [`clang/lib/Basic/DarwinSDKInfo.cpp`](https://github.com/llvm/llvm-project/blob/901817e3a9c037c14f67a909f10f10b6acab270b/clang/lib/Basic/DarwinSDKInfo.cpp), [`clang/lib/Driver/ToolChains/Darwin.cpp`](https://github.com/llvm/llvm-project/blob/901817e3a9c037c14f67a909f10f10b6acab270b/clang/lib/Driver/ToolChains/Darwin.cpp)

**Details:**

The deployment target that Clang uses if neither the command line nor the environment gives one.
- The value is the version of the Open SDK, for every platform. In the four test inputs, which are macOS SDKs,  
  the key equals `Version`.
- Clang reads the key since commit 901817e3a9 (August 2026) and ignores the whole file without it, with the warning  
  "SDK settings were ignored as 'SDKSettings.json' could not be parsed". It reads it only at the top level of the file.
- Before that commit, also in LLVM 23.1.6, Clang used `Version` for this, so the default stays the same.

---

### `MaximumDeploymentTarget`

**Files:**

- `lib/meta.sh`

**Source:**

- [LLVM](https://github.com/llvm/llvm-project/tree/llvmorg-23.1.6) 23.1.6, test inputs: [`clang/test/Driver/Inputs/MacOSX15.1.sdk/SDKSettings.json`](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.6/clang/test/Driver/Inputs/MacOSX15.1.sdk/SDKSettings.json)

**Details:**

The release with `.99`, the form that clang accepts for "any later bugfix release"; the test inputs show the form.

---

### `VersionMap.macOS_iOSMac`, `VersionMap.iOSMac_macOS`

**Files:**

- `lib/meta.sh`
- `helpers/avail_dsl.py`

**Sources:**

- [Clang](https://github.com/llvm/llvm-project/tree/llvmorg-23.1.6) 23.1.6: [`clang/lib/Driver/ToolChains/Darwin.cpp`](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.6/clang/lib/Driver/ToolChains/Darwin.cpp)
- [AvailabilityVersions](https://github.com/apple-oss-distributions/AvailabilityVersions/tree/AvailabilityVersions-157.2)

**Details:**

- 10.15 is 13.1: `minimumMacCatalystDeploymentTarget()` in `Darwin.cpp`.  The Open SDK of a release before 10.15 (macOS 10.9 to 10.13)  
  has no `VersionMap`: Mac Catalyst starts with 10.15, and Clang reads the map only for it.
- The iOS version of the Open SDK's macOS release comes from the DSL of AvailabilityVersions (`helpers/avail_dsl.py --ios-version`).
- The map of macOS 10.15 has only the entries `10.15` and `13.1`: the iOS version of its own release (13.0) would be a second `10.15` key
  that replaces 13.1 in Clang's reader.

---

### `SupportedTargets.macosx.Archs`

**Files:**

- `lib/meta.sh`

**Source:**

- [Clang](https://github.com/llvm/llvm-project/tree/llvmorg-23.1.6) 23.1.6: [`clang/lib/Driver/ToolChains/Darwin.cpp`](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.6/clang/lib/Driver/ToolChains/Darwin.cpp) (`getArchTypeForMachOArchName`)

**Details:**

`arm64`, `arm64e`, `x86_64`, `x86_64h`: the `-arch` names that the driver maps to macOS triples.  
For macOS 10.9 to 10.13: `i386`, `x86_64`, `x86_64h` (10.14 and 10.15: `x86_64`, `x86_64h`) (the driver maps `i386` to `i386-apple-macosx`; these SDKs have no arm64).

---

### `SupportedTargets.macosx.LLVMTargetTripleSys`, `.LLVMTargetTripleVendor`

**Files:**

- `lib/meta.sh`

**Source:**

- [LLVM](https://github.com/llvm/llvm-project/tree/llvmorg-23.1.6) 23.1.6: [`llvm/lib/TargetParser/Triple.cpp`](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.6/llvm/lib/TargetParser/Triple.cpp) and the driver

**Details:**

`macos`, `apple`: the triple `arm64-apple-macos`, as in `Triple.cpp` (`macos`) and the driver.

---

### `SupportedTargets.macosx.MinimumDeploymentTarget`

**Files:**

- `data/releases.txt` (the column `min-target`, with the sources in its comment)
- `lib/meta.sh`

**Sources:**

- [Xcode Support](https://developer.apple.com/support/xcode/) (developer.apple.com, read on 2026-11-28): the columns "SDK" and "Deployment Targets" of the table of Xcode versions (Xcode 14.0 and later)
- [Xcode Support, archived on 2024-12-19](https://web.archive.org/web/20241219091913/https://developer.apple.com/support/xcode) (web.archive.org): the same table with the rows of Xcode 10.2 to 13.4
- [Clang](https://github.com/llvm/llvm-project/tree/llvmorg-23.1.6) 23.1.6: [`llvm/lib/TargetParser/Triple.cpp`](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.6/llvm/lib/TargetParser/Triple.cpp) (`getMinimumSupportedOSVersion`)
- [OSXCross](https://github.com/tpoechtrager/osxcross/tree/8d457942c0237df988eb191c1c88546ad09e2696) 8d45794: [`wrapper/src/target.cpp`](https://github.com/tpoechtrager/osxcross/blob/8d457942c0237df988eb191c1c88546ad09e2696/wrapper/src/target.cpp)

**Details:**

The lowest macOS release that a program built with the SDK may target (`-mmacosx-version-min`, `MACOSX_DEPLOYMENT_TARGET`);
OSXCross reads it (`wrapper/src/target.cpp`, `readSDKInfo`) and, with `OSXCROSS_CHECK_MIN_DEPLOYMENT_TARGET` set, refuses a lower target.
The value of a release is the lowest target of the Xcode versions that first shipped the SDK of that release,
`--min-deployment-target` or `OPEN_SDK_MIN_DEPLOYMENT_TARGET` sets another one:

| Release of the SDK | Lowest target | Note |
|---|---|---|
| 10.9 to 10.15 | 10.6 | 1 |
| 11.3 | 10.9 | 2 |
| 12.3 | 10.9 | 3 |
| 13.3, 14.3, 15.5 | 10.13 | 4 |
| 26.0, 26.5 | 11.0 | 5 |

1. Xcode Support (archived): Xcode 10.2.x (SDK macOS 10.14.4) "macOS 10.6-10.14.4", Xcode 10.3 (10.14.6) "macOS 10.6-10.14.6",
   Xcode 11 (10.15) "macOS 10.6-10.15", Xcode 12 (10.15.6) "macOS 10.6-10.15.6". The table has no row before Xcode 10.2.
2. Xcode Support (archived): Xcode 12.5 (SDK macOS 11.3) "macOS 10.9-11.4", Xcode 12.5.1 "macOS 10.9-11.5", Xcode 13 "macOS 10.9-11.3".
3. Xcode Support (archived): Xcode 13.3 and 13.4 (SDK macOS 12.3) "macOS 10.9-12.3". Xcode 14.0.x shipped the SDK too, with "macOS 10.13–12.5".
4. Xcode Support: Xcode 14.3 (SDK macOS 13.3) "macOS 10.13–13.3", Xcode 15.x (SDK 14.0 to 14.5) "macOS 10.13–14.x", Xcode 16.4 (SDK 15.5) "macOS 10.13–15".
   No Xcode shipped the SDK of macOS 14.3 itself; those of 14.2 and 14.4 have the same lowest target.
5. Xcode Support: Xcode 26 (SDK macOS 26) "macOS 11-26", Xcode 26.5 (SDK 26.5) "macOS 11-26.5".

An arm64 program targets macOS 11.0 or later at any rate: Clang raises a lower target for arm64 (`getMinimumSupportedOSVersion`).
A target below 10.8 needs the startup objects of [Csu](#startup-objects-csu), which an SDK made for such a minimum has in `usr/lib`.

**Chosen by the generator:**

- 10.6 for macOS 10.9 to 10.13: no source gives the lowest target of Xcode 5 to 10.1; 10.6 is that of Xcode 10.2 to 12 (note 1).

---

### `OpenSDKGeneratorCommit`

**Files:**

- `lib/meta.sh`
- `lib/common.sh` (`generator_commit`)

**Source:**

- none, an own value of this generator, no Apple key

**Details:**

The 40 characters of the commit of this repository  
(`git rev-parse HEAD`) that built the Open SDK, also in `SDKSettings.plist` and as `generator.commit` of `OpenSDK.json`.  
`-modified` is added to the commit if tracked files have changes; the value is `unknown` if the commit cannot be read (not a checkout, no `git`).

**Checks:** Clang reads only the keys it knows (`DarwinSDKInfo` in `clang/lib/Basic/DarwinSDKInfo.cpp`), OSXCross  
(`wrapper/src/target.cpp`) only the keys listed above; an unknown key is ignored (tested with Clang 23).
