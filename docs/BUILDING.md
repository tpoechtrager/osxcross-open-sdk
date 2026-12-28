# Building the SDK

How to build the SDK with `make-open-sdk.sh`. Back to the [README](../README.md).

## Quick start

```sh
./make-open-sdk.sh                  # full SDK of macOS 26.5 -> out/
./make-open-sdk.sh --core           # core SDK
./make-open-sdk.sh --macos 14.3     # SDK of macOS 14.3
./make-open-sdk.sh --macos 14.3,26.5  # both, one after the other
./make-open-sdk.sh --macos all --core # the core SDK of every release
./make-open-sdk.sh --release        # the SDKs of the GitHub releases, with SHA256SUMS
./make-open-sdk.sh --release --jobs 4  # the same, four SDKs at the same time
./make-open-sdk.sh --release-all    # every SDK of every release, with SHA256SUMS
./make-open-sdk.sh --release-other-platforms  # the SDKs of iOS, tvOS, watchOS and visionOS (experimental)
./make-open-sdk.sh --release-all-platforms  # the SDKs of --release and --release-other-platforms
./make-open-sdk.sh --list-releases  # releases that can be built
./make-open-sdk.sh --help           # all options
```

A run clones about 450 MB of sources (pinned tags).

## Dependencies

All hosts need:

- `bash` 3.2 or newer, `git` with `git-lfs`, `python3` 3.7 or newer, `perl`, GNU `make`
- `flex` and `yacc` (or `bison`)
- `clang` 11 or newer (tested: 11, 14, 16, 17 and 23; Clang 10 does not know macOS 11);  
  the SDKs with i386 (macOS 10.9 to 10.13) need Clang 13 or newer and `llvm-nm` (next to `clang` or in the `PATH`):  
  they compile the sources of libc++ for i386 (Clang 12 lacks what the headers of LLVM 16 use)
- `tar` and `xz` (or `bsdtar`)
- `curl`, for the full SDK (the sqlite archive)

The script checks the tools at the start and names the missing ones.

What to install besides the base system:

**Linux** (Debian/Ubuntu):

```sh
apt install git git-lfs curl python3 perl make flex bison clang xz-utils
```

**macOS:** the Command Line Tools provide `git`, `curl`, `python3`, `perl`, `make`, `flex`, `clang` and `bsdtar`  
(`xz` is not needed, `bsdtar` compresses). Their `yacc` is a stub that needs Xcode, so add `bison`  
and `git-lfs` from MacPorts or Homebrew:

```sh
xcode-select --install
brew install bison git-lfs   # or: port install bison git-lfs
```

**FreeBSD** (packages; `clang`, `flex`, `yacc`, `xz` and `bsdtar` are in the base system):

```
git git-lfs curl python3 perl gmake bash
```

**OpenBSD** (packages; `clang`, `flex`, `yacc` and `bsdtar` come from the base system or the packages):

```
git git-lfs curl python3 perl gmake bash xz
```

The script looks for bison in `/opt/local/bin`, `/opt/homebrew/opt/bison/bin` and `/usr/local/opt/bison/bin`;  
`OPEN_SDK_YACC` names another one.

**Tested:** the SDKs of macOS 26.5 (full and `--core`) are built on Linux, macOS 26.0 (Intel, `/bin/bash` 3.2),  
FreeBSD 15.1 and OpenBSD 8.0 with the same `--tree-hash`; the unit tests ran on macOS.  
The `clang` of FreeBSD and OpenBSD has no `stdbool.h`, `stdarg.h` and `float.h`;  
the symbol scans then bring their own (see [SOURCES.md](SOURCES.md#c-headers-of-the-scans)).

## Options (`./make-open-sdk.sh`)

| Option | Meaning |
|---|---|
| `--macos VERSION` | another macOS release (`--list-releases`, `data/releases.txt`; default 26.5; full SDK from 10.14, core SDK from 10.9) |
| `--macos LIST` | several releases, comma-separated (`14.3,26.5`) or `all` (every release of `data/releases.txt`) |
| `-j NUM`, `--jobs NUM` | with several SDKs: build up to `NUM` of them at the same time (default 1, see below) |
| `--release` | the SDKs of the GitHub releases (the `published` column of `data/releases.txt`) |
| `--release-all` | every release, the full SDK (where there is one) and the core SDK of each |
| `--release-other-platforms` | the core SDKs of iOS, tvOS, watchOS and visionOS (`data/release-other-platforms.txt`; [experimental](PLATFORMS.md#ios-tvos-watchos-and-visionos-experimental)) |
| `--release-all-platforms` | the SDKs of `--release` and `--release-other-platforms` in one run |
| `--min-deployment-target VERSION` | lowest deployment target in `SDKSettings.json` (default: the `min-target` column of `data/releases.txt`: 10.6 for macOS 10.9 to 10.15, 10.9 for 11.3 and 12.3, 10.13 for 13.3 to 15.5, 11.0 for 26.0 and 26.5; below 10.9 the SDK gets the startup objects of Csu) |
| `--core` | the core SDK (no `libs` and `frameworks` steps) |
| `--platform NAME` | the SDK of another platform (`iphoneos`, `iphonesimulator`, `appletvos`, `appletvsimulator`, `watchos`, `watchsimulator`, `xros`, `xrsimulator`); needs `--core` and `--macos 26.x` ([experimental](PLATFORMS.md#ios-tvos-watchos-and-visionos-experimental)) |
| `--ios-version 10.3` | with `--platform iphoneos`: `iPhoneOS10.3.sdk` for `armv7`, `armv7s` and `arm64` (headers and sources of 26.5, see [sources](SOURCES.md)) |
| `--ios-version 4.2` | with `--platform iphoneos`: `iPhoneOS4.2.sdk` for `armv6` and `armv7`, with `libstdc++` instead of libc++ (see [sources](SOURCES.md)) |
| `--libcxx VERSION` | libc++ of another LLVM release (16.0.6 to 22.1.8, see [libc++](LIBCXX.md)) |
| `--clang PATH` | the clang that builds the host tools and parses the headers |
| `-w`, `--work-dir DIR` | sources and build files (default `build/`) |
| `-o`, `--output-dir DIR` | where the tarball goes (default `out/`) |
| `-s`, `--steps "STEPS"` | run only these steps; they use the staging of an earlier run and stop if it was made for another release, variant, libc++ or deployment target |
| `--tree-hash` | print a SHA-256 over the file tree (types, names, link targets, executable bits and contents) after the tarball |
| `--force` | replace an output file that this script did not make; with `--release` and the other `--release-*` options, also build from a checkout with changes |
| `-v`, `--verbose` | also show the output that otherwise goes only to logs, and every command that the steps run (lines that start with `+`); it is in `build.log` too |
| `--clean`, `--clean-all` | delete the build files (keeping `src/`), or the work directory |
| `--show-config`, `--version` | print what would be built, or the commit of the script |

Relative paths are taken from the current directory. The script reads only its options and the variables  
`OPEN_SDK_WORK_DIR`, `OPEN_SDK_OUTPUT_DIR`, `OPEN_SDK_CLANG`, `OPEN_SDK_YACC`, `OPEN_SDK_BUILD_VERSION`,  
`OPEN_SDK_MIN_DEPLOYMENT_TARGET`, `OPEN_SDK_SWIFT_PKG`, `OPEN_SDK_AV_TAG`, `OPEN_SDK_BSDTAR` and  
`OPEN_SDK_CPUS=<num>` (the processes that a build runs at a time; default: the CPUs that it may use).  
The variables of OSXCross (`SDK_VERSION`, `TARBALL_DIR`, ...) have no effect.

**Output:** `out/MacOSX<VER>-open-sdk-<hash>.tar.xz`, or `MacOSX<VER>-open-core-sdk-<hash>.tar.xz` with `--core`.  
The `-open` keeps it apart from a tarball made from Apple's SDK. What `<hash>` is, is in the [README](../README.md#getting-the-open-sdk);  
how an SDK names its commit, in [Identifying an SDK](#identifying-an-sdk).

**Several SDKs.** With `--macos LIST` (or `all`) the script builds the SDKs one after the other (`--jobs`: several  
at the same time), each by a run of itself in `<work-dir>/<VERSION>` (`<VERSION>-core` with `--core`); a list of one release is a normal run.  

- The sources are not shared: the clones of `src/` hold one tag per project, and the releases use different tags.
- Without `--core`, `all` makes the core SDK of the releases that have no full SDK (10.9 to 10.13);
  a release that is named needs `--core` for that, as with one release.
- A SDK that fails does not stop the others; the script lists the failed ones and exits with status 1.
- `--libcxx` and `OPEN_SDK_BUILD_VERSION` need exactly one release.
- `--clean`, `--clean-all` and `--show-config` act on every SDK of the list.

**`-j NUM`, `--jobs NUM`.** With `NUM` above 1 up to `NUM` of the SDKs of `--macos LIST` or of the `--release*` options  
are built at the same time:

```sh
./make-open-sdk.sh --release-all --jobs 6
```

- The output is one line when an SDK starts and one when it ends (name, `ok` or `failed`, seconds).  
  If stderr is a terminal, a line below them is redrawn with the progress and the step of each running build:  
  `make-open-sdk.sh: 46 %, 5 of 15 done | 12.3 full: Frameworks | 26.5 full: Stubs`.  
  The percentage counts the steps that have ended, weighted by their usual duration (not `fetch`).  
  The details are in the `build.log` in the work directory of the SDK, whose path is printed if it fails.  
  The output of `-v` goes only there too.
- The tree hashes, the list of failed SDKs, the exit status and `SHA256SUMS` are the same as without `--jobs`.
- Ctrl+C and `SIGTERM` stop all running builds with their child processes and delete their unfinished tarballs.  
  The work directories stay.
- Ctrl+Z stops the script, not the builds that it has started.
- A build runs several processes itself. Each runs at most CPUs / N of them, N the smaller of `NUM`  
  and the number of SDKs (at least 1, `OPEN_SDK_CPUS`); only `xz` still uses every CPU.  
  A `NUM` near the number of CPUs needs much memory and gains little.
- The builds compile the host tools once.
- Without `--jobs` the first line of the output points to the option.
- With one SDK `--jobs` has no effect. `--clean`, `--clean-all` and `--show-config` take the SDKs one after the other.

`--release` builds the SDKs of the `published` column of `data/releases.txt` into `<output-dir>/release/<commit>/`,  
`--release-all` every SDK of every release into `<output-dir>/release-all/<commit>/`, and  
`--release-other-platforms` the SDKs of `data/release-other-platforms.txt` into  
`<output-dir>/release-other-platforms/<commit>/`, each in the work directory `<work-dir>/<platform>-<version>`.  
`--release-all-platforms` builds the SDKs of `--release` and `--release-other-platforms` into  
`<output-dir>/release-all-platforms/<commit>/`.  
None of them goes with `--macos`, `--core` or `--platform`.  
Each directory gets a `SHA256SUMS` file (sorted by name, the format of `sha256sum` and `shasum -a 256`; only if all were made).  
With `--steps` without `tarball` no `SHA256SUMS` is written; else an old one is removed before the builds start.  
They stop if the commit of this repository is `-modified` or `unknown`.  
With `--tree-hash`, the tree hashes of all SDKs are printed again at the end.

**Steps:** `fetch host headers stubs cxx libs frameworks meta tarball`. `fetch` checks every clone  
against the commit in `data/manifests/` and stops if a tag was moved. A failing step stops the script;  
the logs are in the work directory.

**Swift add-on** (not a default step): adds stubs of the Swift runtime, made from the dylibs  
of the swift.org package (Apache 2.0; the script has no checksum for it) and needs bsdtar.  
Swift 6.4.3 was tested with the full SDK and deployment target 14.0 (the lowest that works):  
`import Swift` and `import CoreFoundation` work.  
SwiftPM packages that need neither `Foundation` nor `import Darwin` build (`swift-collections`, `swift-algorithms`,  
`swift-numerics`, `swift-atomics`); `swift-system` needs `Darwin`, `swift-argument-parser` needs `Foundation`.

```sh
OPEN_SDK_SWIFT_PKG=swift-<version>-RELEASE-osx.pkg ./make-open-sdk.sh -s swift
```

## Other platforms (experimental)

The SDKs and their limits are in [PLATFORMS.md](PLATFORMS.md#ios-tvos-watchos-and-visionos-experimental). Their check:

```sh
tests/platform-check.sh --sdk TARBALL --platform iphoneos --llvm LLVM_BIN_DIR
```

It links C, C++ and Objective-C programs and checks the Mach-O files; it runs nothing.  
32-bit ARM needs `ld64` of cctools-port (`--ld-armv7 LD`, ...).

## Identifying an SDK

Every SDK contains files that say which build it is:

- `OpenSDK.json` in its root: the generator commit hash, the macOS release, the variant, the libc++ release, and  
  the tag and commit hash of every project.
- `SDKSettings.json` and `SDKSettings.plist`: the generator commit hash (key `OpenSDKGeneratorCommit`).

The hash is `unknown` if the generator is not a git checkout, and ends with `-modified` if tracked files  
are changed; the script warns in both cases.  
With `unknown`, the notices in the changed headers carry the day of the build instead of the date of the commit,  
and the SDK is not reproducible; the script warns about that too.

## Reproducible builds

Two builds give the same file tree if they use

- the same commit of this repository, and
- the same macOS release and the same options (`--core`, `--libcxx`, `--min-deployment-target`).

The compiler does not matter (tested: Clang 11 to 23; the libc++ names of i386 with Clang 13 to 23), except for `usr/lib/gcrt1.o`  
in the SDKs of macOS 10.9 to 10.14: it is compiled, and its code depends on the version of Clang (the same with Clang 20, 22 and 23).  
The `.tar.xz` files themselves can still differ, depending on the versions of `tar` and `xz`. `make-open-sdk.sh --tree-hash` prints a hash of the file tree  
instead: two builds that match in the points above print the same hash.

## Tests

```sh
tests/lint.sh                                     # bash -n, shellcheck, Python syntax
tests/unit/run.sh                                 # helpers, data files, options and shell functions
tests/sdk-check.sh out/MacOSX26.5-open-sdk-<hash>.tar.xz # every header alone
tests/run.sh --osxcross ~/dev/osxcross --sdk out/MacOSX26.5-open-sdk-<hash>.tar.xz      # the test programs
tests/projects.sh --osxcross ~/dev/osxcross --sdk out/MacOSX26.5-open-sdk-<hash>.tar.xz # the projects of TESTED.md
```

`tests/sdk-check.sh` compiles every header of `usr/include` on its own (C and C++, for the architectures of the SDK;  
`--gcc` also with GCC); the headers that fail in every release are in `tests/data/header-allow.txt`, those of  
macOS 10.9 to 10.15, 12.3 and 13.3 in `tests/data/header-allow-<release>.txt`. The SDKs of the other platforms (`--platform`) are checked the  
same way; their further failing headers are in `tests/data/header-allow-embedded.txt`. `tests/run.sh` builds `tests/programs/` for the architectures of the SDK  
and runs them on a Mac with `--ssh HOST`. Last result: every SDK passes both checks, the core SDKs of all 14 releases  
(macOS 10.9 to 26.5) and the full SDKs of the 9 releases from macOS 10.14 on. Their x86_64 programs ran on macOS 26.0,  
the i386 programs of the core SDKs of macOS 10.9 to 10.13 on macOS 10.14.

**OSXCross of the tests** (`tests/run.sh`, `tests/projects.sh`):
- `--osxcross DIR`: an OSXCross target, or a checkout whose `target/` is used if it is built;  
  otherwise a target is built from `git archive` of the checkout (the checkout is never written).
- Without `--osxcross`, OSXCross is cloned (`OSXCROSS_GIT`, `OSXCROSS_REF`; default: master of  
  github.com/tpoechtrager/osxcross) and built.
- A built target is kept in `build/osxcross` for the next run; `--flavor llvm|stable` builds one also  
  if the checkout has a target.
- `--sdk` is needed: it is always the SDK that is tested, selected with `SDKROOT`, so one target builds with every SDK.
- The directory of a run (the programs of `tests/run.sh`, the builds and logs of `tests/projects.sh`) is deleted at the end; if something failed it is kept
  (`--keep` keeps it always), and `tests/projects.sh` does not delete it after Ctrl-C or in a later run then: you delete it.
- `tests/run.sh --without-osxcross --sdk SDK --llvm DIR` uses clang and `ld64.lld` directly.
- **i386** (the SDKs of macOS 10.9 to 10.13) needs an OSXCross of the build flavor `stable` or `latest`: they link with cctools `ld64`
  and libtapi, which read the `.tbd` files and know i386. Their `osxcross-conf` lists i386 in `OSXCROSS_SUPPORTED_ARCHS`; the `llvm`
  flavor lists only x86_64 (`ld64.lld` cannot link i386), and so does `--without-osxcross`. `tests/run.sh` builds the architectures of the
  SDK that the OSXCross lists, leaves i386 out otherwise with a note, and refuses `--arch i386` then;
  `tests/projects.sh` the same (`--arch "x86_64 i386"`, `--target` sets the deployment target), and tests i386 on a Mac that runs its i386 test program.
- **i386 programs** run only on a Mac that runs them (`--ssh HOST`: the script copies the built i386 program `hello` there and runs it; if that works, the
  i386 programs run there too). A program that asks for a newer macOS than the Mac has (its `LC_BUILD_VERSION` or `LC_VERSION_MIN_MACOSX`) is not run:
  "run skipped ... (needs macOS X)".
- OSXCross takes 10.6 as the default deployment target for these SDKs, with libstdc++ as the C++ library, which the SDKs of macOS 10.9 to 10.13
  have: its `build.sh` works with them. `tests/run.sh` sets `MACOSX_DEPLOYMENT_TARGET` to the lowest one of the SDK;
  `--target VERSION` (or `--target release`, the release of the SDK) builds for another target, and leaves out the programs that need a higher one
  (libc++ needs 10.7). A link that prints `Csu support file ... not found` (a missing startup object) fails, and so does a program
  whose `LC_VERSION_MIN_MACOSX` or `LC_BUILD_VERSION` names another target than the requested one (arm64: 11.0 at least).

**`tests/projects.sh`** builds the projects of [TESTED.md](TESTED.md) for the architectures of the SDK that OSXCross lists  
(`--arch`), for the deployment target of TESTED.md (`--target`: 11.0, for an SDK before macOS 11.0 its release), and, with `--ssh HOST`, runs the x86_64 and i386 programs  
and tests of the projects on a Mac.
- The sources (URL, SHA-256), recipes and tests are in the script; downloads are kept in `build/projects/dl`.
- `--list` shows the projects of the groups, `--only "NAME ..."` builds some of them (and what they need).
- Groups (`--group`): `main` (the default), `compilers` (LLVM, compiler-rt, cctools-port: very large),  
  `games` (Cube 2: Sauerbraten with the SDL frameworks of SDL's releases; needs `7z` or `7zz`) and `all`.
- With a core SDK the projects that need the full SDK are shown as "full only"; a project whose tool is  
  missing as "no tool". Neither counts as a failure.
- The test of Cube 2: Sauerbraten opens a window: the user of `--ssh` must be logged in at the Mac.

## New macOS releases

`tools/manifest.py --new <version>` writes the manifest of a release from distribution-macOS.  
Then add a line to `data/releases.txt` (libc++ release, variants, `ProductBuildVersion` with its source, lowest deployment target,
architectures),  
the LLVM release to `data/libcxx-versions.txt` if it is new, the versions of the other platforms  
to `data/availability-extra.dsl` and their builds to `data/platform-builds.txt`, build, check with `tests/sdk-check.sh` and `tests/run.sh`,  
and update the docs.  
The lists of `data/symbols/doc/` come from Apple's documentation: `tools/doc_symbols.py --help` says  
how to make them again from newer pages.
The list of CoreFoundation needs the `Headers` of a built SDK (`--headers`): it has only the names that no header mentions,  
so make it again after a change of those headers.
