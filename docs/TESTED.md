# Tested projects and programs

For macOS, open source projects were built. For the other platforms, the tests are mostly small programs.

## macOS

These open source projects were built with the full Open SDK of macOS 26.5 for x86_64 and arm64.  
Their x86_64 programs ran on macOS 26.0, with the project's own tests or a short check.  
`tests/projects.sh` builds and tests them, except the Rust crates (see [BUILDING.md](BUILDING.md#tests)).

### Projects

- **Compression:** `zlib`, `bzip2`, `xz`, `zstd`, `lz4`, `brotli`, `libarchive`
- **Data formats:** `expat`, `libxml2`, `libyaml`, `jansson`, `cJSON`, `json-c`, `jq`,  
  `sqlite`, `pcre2`, `oniguruma`, `nlohmann-json`
- **Network and crypto:** `curl` (also with SecureTransport), `c-ares`, `nghttp2`, `libssh2`, `mbedtls`,  
  `libressl`, `libsodium`, `libevent`, `libuv`, `openssh`, `rsync`, `openvpn`, `aria2` (SecureTransport),  
  `libzip` (CommonCrypto), `sudo` (OpenPAM; `visudo` runs), `tcpdump` (libpcap)
- **C++:** `fmt`, `spdlog`, `googletest`
- **Build tools:** `cmake`, `ninja`, `gnumake`, `pkgconf`
- **Images and fonts:** `libpng`, `libjpeg-turbo`, `libtiff`, `freetype`
- **Shells and editors:** `bash`, `nano`, `less`, `tmux`, `vim` (without its Darwin part), `lua`, `ncurses`, `readline`, `libedit`
- **GNU and other tools:** `coreutils`, `grep`, `sed`, `gawk`, `findutils`, `file`, `gettext`, `libiconv`,  
  `gmp`, `mpfr`, `libffi`, `xxhash`, `lmdb`, `redis`
- **Version control:** `git`, `libgit2` (also with SecureTransport)
- **File system events:** the `git` fsmonitor daemon, `fswatch`, `efsw` (a program watches a directory)
- **IOKit device families:** `htop` (its disk I/O meter reads `IOKit/storage`), `hidapi` (`hidtest`),  
  `libusb` (`listdevs`, `testlibusb` and its tests `set_option`, `init_context`), `dfu-util`,  
  `libfido2` (`fido2-token`; IOKit HID), `osx-cpu-temp` (SMC),  
  `libserialport` (`list_ports`; IOKit serial)
- **OpenGL:** `glew` (a program makes a context with the software renderer and calls `glewInit`)
- **Games (OpenGL):** `Cube 2: Sauerbraten` (with the SDL2 frameworks of SDL's releases; shows its menu and plays a map)
- **Rust crates** (Rust 1.100, OSXCross as the linker; the crates declare what they use of the frameworks):
  - `winit` (opens a window)
  - `core-graphics`, `core-text`
  - `cpal` (lists the audio devices)
  - `enigo`, `global-hotkey` (Carbon) were built, but not tested
  - `rdev` (Carbon; display size)
  - `sysinfo` (OpenDirectory; memory, CPUs, disks; x86_64 only)
  - `wry` with `tao` (WebKit) were built, but not tested
  - `rfd` (UniformTypeIdentifiers) was built, but not tested; it needs `-framework CoreGraphics` as well
  - `glutin` with `glow` (a window with an OpenGL context; draws and reads a pixel back)
  - `eframe` with the glow backend (OpenGL; opens its window and draws frames)
  - `skia-safe` with the prebuilt Skia (draws into a bitmap)
  - `wgpu` was built, but not tested
  - `xcap` (AVFoundation, CoreMedia; lists the monitors), `nokhwa` (AVFoundation; lists the cameras)
  - `macroquad` (ImageIO, Vision, MetalKit) was built, but not tested
- **Compilers and tools:**
  - `LLVM/Clang` (the compiler works on macOS)
  - `cctools-port` (builds, and its tools work on macOS)
  - `compiler-rt` (builds, and its runtimes work on macOS)
- **Swift** (6.4.3 with the Swift add-on and SwiftPM, deployment target 14.0):  
  `swift-collections`, `swift-algorithms`, `swift-numerics`, `swift-atomics` (a program uses their libraries)

### Older releases

Older releases were tested with fewer projects:

- **Full 11.3, 12.3 and 13.3:** `curl`, `htop`, `libgit2`, `fswatch`, `hidapi`, `libusb`, `sudo`, `glew`,  
  `osx-cpu-temp`, `efsw`, `libfido2`, `tcpdump`, `libserialport` (built, not run)
- **Full 10.14 and 10.15:** `curl`, `git`, `libgit2`, `fswatch`, `hidapi`, `libusb`, `glew` (built, not run)
- **Core 10.13:** `LLVM/Clang` for x86_64 and i386 (ran on macOS 10.14)

### Not covered

- The Xcode generator of `cmake` is switched off: it needs the headers of `ApplicationServices`.
- C and Objective-C code that includes the headers of `Foundation`, `AppKit` or `Metal` (the SDK has only their link stubs).

### What the builds showed

- Some projects exposed errors of the SDK (missing headers or symbols); they are fixed.
- Several projects needed a workaround in the project or the toolchain (a `configure` option, a `make` variable,  
  a newer `config.sub`).

## Other platforms (experimental)

Small test programs ran in Apple's simulators on macOS, on an iPod touch, and with `macho-run`  
on Linux.

### Apple's simulators

- On macOS 27.3, the iOS, tvOS and watchOS 26.5 simulators ran the corresponding tests in  
  `tests/programs` on `arm64` and on `x86_64` under Rosetta. The tests cover C, C++, Objective-C with  
  and without ARC, exceptions, `libdispatch`, `os_log`, `libiconv` and `libresolv`. They were built with  
  Clang 23.1.8 and `ld64.lld`, targeting 13.0 for iOS and tvOS, 7.0 for watchOS, and 26.5.  
  The visionOS simulator was not tested.
- At runtime, those simulators were missing 34 of about 6,200 symbols in the `arm64` stubs and 35 of  
  about 6,300 in the `x86_64` stubs. Most are older functions still named in the source or headers,  
  such as `vm_region` and `profil`.

### iPod touch

- An iPod touch 2G running iOS 4.2.1 ran a C++98 program with the system's `libstdc++`. It also ran  
  programs built with an experimental GCC 17 and its own `libstdc++`, including Clang 23.1.8.

### `macho-run` on Linux

- C, C++ and Objective-C tests built with the iOS, tvOS, watchOS and visionOS 26.5 SDKs, including  
  their simulator SDKs, ran in `macho-run` (`arm64`, `x86_64` and `arm64_32`).
- With iOS 10.3, C++ tests for threads and exceptions ran in `macho-run` on `armv7`, and on `arm64`  
  with deployment targets of 7.0 and 9.0.
- For iOS 4.2 on `armv6`, `macho-run` ran C tests and C++ tests for threads, exceptions and  
  `std::tr1`. GCC 16.2 built the C++ tests with its own `libstdc++`.
- On 32-bit ARM, C tests using `libdispatch` ran only with a fix that has yet to land in  
  `macho-run`. Objective-C tests need an Objective-C runtime for 32-bit ARM, which `macho-run`  
  still lacks.
- `zlib`, `xz` and `lua` were built with Clang for iOS on `arm64` (26.5 SDK, deployment target 13.0)  
  and `armv7` (10.3 SDK, deployment target 6.0). They passed a quick check in `macho-run`.

### GCC

- An experimental [GCC port](https://github.com/tpoechtrager/gcc-apple-platforms) outside upstream GCC  
  built its runtime libraries for `armv6` (iOS 4.2), `armv7` (iOS 6.0), `arm64` (iOS, deployment  
  target 13.0) and `arm64_32` (watchOS 7.0).  
  C and C++ tests ran in `macho-run`. On `armv6` and `arm64`, they ran at both `-O0` and `-O2`,  
  with `libstdc++` linked statically and as a dylib.
- On `armv6`, a C object that GCC compiled with `-fexceptions` needs `-lgcc_eh` because `macho-run` lacks  
  `___gcc_personality_sj0` from `libgcc_s.1`. On `arm64`, a program built from GCC and Clang  
  objects aborted when it threw a C++ exception. GCC passed `-no_compact_unwind` to the linker.  
  Without that option, the program ran.

### Only linked

- Testing covered linking only for `arm64e`, `armv7s` and `armv7k`.
