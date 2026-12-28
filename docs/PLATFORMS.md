# Platforms

The SDKs that `make-open-sdk.sh` builds, all from open source.  
Back to the [README](../README.md).

- [macOS](#macos)
- [iOS, tvOS, watchOS and visionOS (experimental)](#ios-tvos-watchos-and-visionos-experimental)

---

## macOS

| macOS | Variants | Architectures | Lowest target | Notes |
|---|---|---|---|---|
| 26.5 (default), 26.0 | full, core | x86_64, arm64 | 11.0 | |
| 15.5, 14.3 | full, core | x86_64, arm64 | 10.13 | |
| 13.3 | full, core | x86_64, arm64 | 10.13 | [what differs](FEATURES.md#macos-113-to-133) |
| 12.3, 11.3 | full, core | x86_64, arm64 | 10.9 | [what differs](FEATURES.md#macos-113-to-133) |
| 10.15, 10.14 | full, core | x86_64 | 10.6 | [what differs](FEATURES.md#macos-1014-and-1015-full) |
| 10.13, 10.12, 10.11, 10.10, 10.9 | core | i386, x86_64 | 10.6 | libstdc++ (GCC 4.2.1); [what differs](FEATURES.md#macos-109-to-1015-core) |

The lowest target is the lowest deployment target, as with Apple's SDK of the release (arm64 starts at 11.0;  
[sources](SOURCES.md#supportedtargetsmacosxminimumdeploymenttarget)).

What full and core contain: [README](../README.md#variants).

```sh
./make-open-sdk.sh                      # MacOSX26.5.sdk, full
./make-open-sdk.sh --core --macos 14.3  # MacOSX14.3.sdk, core
```

All options: [BUILDING.md](BUILDING.md).

## iOS, tvOS, watchOS and visionOS (experimental)

These are core SDKs for command line programs and libraries in C, C++ and Objective-C (runtime only),  
for example to test a compiler or a portable library for these targets. They have no frameworks,  
so they cannot build apps.

| SDK | Architectures | Lowest target |
|---|---|---|
| `iPhoneOS26.5.sdk` | `arm64` (and `arm64e`) | 13.0 |
| `iPhoneSimulator26.5.sdk` | `x86_64`, `arm64` | 13.0 |
| `AppleTVOS26.5.sdk` | `arm64` | 13.0 |
| `AppleTVSimulator26.5.sdk` | `x86_64`, `arm64` | 13.0 |
| `WatchOS26.5.sdk` | `arm64_32`, `arm64` (from 26.0), `armv7k` (below 9.0) | 7.0 |
| `WatchSimulator26.5.sdk` | `x86_64`, `arm64` | 7.0 |
| `XROS26.5.sdk` (visionOS) | `arm64` | 1.0 |
| `XRSimulator26.5.sdk` | `x86_64`, `arm64` | 1.0 |
| `iPhoneOS10.3.sdk` | `armv7`, `armv7s`, `arm64` (from 7.0) | 5.0 |
| `iPhoneOS4.2.sdk` | `armv6`, `armv7` | 4.2 |

- `armv7k` is for deployment targets below watchOS 9. By a rule of the generator, an SDK of watchOS 27 will not have it,  
  as `release/6.4.x` of swift-build rejects it ([source](SOURCES.md#iphoneos-103-sdk-armv7-armv7s-arm64-and-armv7k)).
- `iPhoneOS10.3.sdk` is for programs that also run on old iOS versions, from 5.0 on, and for the 32-bit devices.
- `iPhoneOS4.2.sdk` has `libstdc++` (GCC 4.2.1) instead of libc++, which iOS has from 5.0 on. It has no `<cxxabi.h>`.

```sh
./make-open-sdk.sh --release-other-platforms                      # all without the tvOS, watchOS and visionOS simulators
./make-open-sdk.sh --core --platform iphoneos                     # iPhoneOS26.5.sdk
./make-open-sdk.sh --core --platform iphonesimulator              # also: appletvos, appletvsimulator,
                                                                  # watchos, watchsimulator, xros, xrsimulator
./make-open-sdk.sh --core --platform iphoneos --ios-version 10.3  # iPhoneOS10.3.sdk
./make-open-sdk.sh --core --platform iphoneos --ios-version 4.2   # iPhoneOS4.2.sdk
```

The tarballs go to `out/` (`--release-other-platforms`: `out/release-other-platforms/<commit>/`).

### Linking

- `ld64.lld` (LLVM's linker) links the 64-bit targets and `arm64_32`.
- 32-bit ARM (`armv6`, `armv7`, `armv7s`, `armv7k`) needs `ld64` of  
  [cctools-port](https://github.com/tpoechtrager/cctools-port), built for the architecture.
- C++ for iOS 4.2 needs `-stdlib=libstdc++`: Clang 16 and later take libc++ by default, which this SDK  
  does not have. The headers of `libstdc++` are C++98 with `std::tr1`; there is no `std::thread`.
- Objective-C needs `-lobjc`.
- In `configure` scripts, put `-fuse-ld=...` into `LDFLAGS`, not into `CC`: with it in `CC`, a check with  
  `-Werror` fails because the option is unused when compiling.

What was run and what was only linked: [TESTED.md](TESTED.md#other-platforms-experimental).

### Limits

- **The 10.3 and 4.2 SDKs have the headers of 26.5.** A header declares functions and macros that the old release  
  did not have. Code that picks a path by a macro (`UTIME_OMIT` for `utimensat`) then does not link.
- **Build with `-Wunguarded-availability`** for an old deployment target.  
  By default Clang warns only about newer functions of iOS 11 and later.
- **A function without an availability annotation is in the link stubs** of every version, so a program can link  
  one that the old release does not have.
- **The libc++ of 10.3 is an approximation** made from the headers and lists of LLVM. Some C++ features  
  compile and do not link (`std::optional::value()`, `std::any_cast`, `std::get` of a `variant`).
- **ARC for iOS 4.2** needs `libarclite` and Foundation, which the SDK does not have.
- `ld64.lld` of LLVM 23.1.6 crashes on an Objective-C program for `arm64_32`: use `ld64` of cctools-port there.
- Where no public source says otherwise, the symbol lists are those of macOS;  
  see [SOURCES.md](SOURCES.md#iphoneos-and-iphonesimulator-sdks-experimental).
