/*
 * SPDX-License-Identifier: 0BSD
 *
 * TargetConditionals.h -- target description macros for macOS, iOS, tvOS, watchOS and xrOS.
 *
 * Written for the osxcross open SDK.  CarbonHeaders-18.1 has an old
 * TargetConditionals.h without the macros of the current systems, and the
 * one in CF is for Linux only.  This one describes macOS, iOS, tvOS, watchOS and xrOS targets (and their simulators;
 * the compiler defines __ENVIRONMENT_IPHONE_OS_VERSION_MIN_REQUIRED__ for an iOS target,
 * __ENVIRONMENT_TV_OS_VERSION_MIN_REQUIRED__ for tvOS, __ENVIRONMENT_WATCH_OS_VERSION_MIN_REQUIRED__ for watchOS, only __ENVIRONMENT_OS_VERSION_MIN_REQUIRED__ for xrOS
 * (LLVM's OSTargets.cpp), and __APPLE_EMBEDDED_SIMULATOR__ for a simulator environment (InitPreprocessor.cpp)) and
 * derives the CPU from compiler predefined macros.  The names are those of
 * CarbonHeaders/TargetConditionals.h (TARGET_CPU_*, TARGET_RT_*,
 * TARGET_OS_MAC, ...) and of macros that open source projects use
 * (TARGET_OS_OSX, TARGET_OS_IOS, TARGET_OS_SIMULATOR, TARGET_OS_MACCATALYST,
 * TARGET_OS_XR, TARGET_OS_DRIVERKIT, TARGET_OS_LINUX in dyld, CF, Security,
 * libmalloc, xnu, mDNSResponder, objc4); a macro that no open source file
 * names is not defined.
 *
 * The values of the TARGET_OS_* macros are those of Clang (clang/include/clang/Basic/TargetOSMacros.def).  It does not
 * have TARGET_OS_XR: that this is 1 on xrOS is chosen.
 *
 * The macOS SDKs have their own copy, data/headers/usr/include/TargetConditionals.h; the values that both give
 * for macOS must stay the same (tests/unit/test_helpers.py).
 */
#ifndef __TARGETCONDITIONALS__
#define __TARGETCONDITIONALS__

/* operating system */
#define TARGET_OS_MAC            1
#define TARGET_OS_WIN32          0
#define TARGET_OS_UNIX           0
#define TARGET_OS_LINUX          0
#if defined(__ENVIRONMENT_IPHONE_OS_VERSION_MIN_REQUIRED__)
#define TARGET_OS_OSX            0
#define TARGET_OS_IPHONE         1
#define TARGET_OS_IOS            1
#define TARGET_OS_WATCH          0
#define TARGET_OS_VISION         0
#define TARGET_OS_XR             0
#elif defined(__ENVIRONMENT_TV_OS_VERSION_MIN_REQUIRED__)
/* tvOS (device or simulator): part of the iPhone family, but not iOS */
#define TARGET_OS_OSX            0
#define TARGET_OS_IPHONE         1
#define TARGET_OS_IOS            0
#define TARGET_OS_TV             1
#define TARGET_OS_WATCH          0
#define TARGET_OS_VISION         0
#define TARGET_OS_XR             0
#elif defined(__ENVIRONMENT_WATCH_OS_VERSION_MIN_REQUIRED__)
/* watchOS (device or simulator) */
#define TARGET_OS_OSX            0
#define TARGET_OS_IPHONE         1
#define TARGET_OS_IOS            0
#define TARGET_OS_WATCH          1
#define TARGET_OS_VISION         0
#define TARGET_OS_XR             0
#elif defined(__ENVIRONMENT_OS_VERSION_MIN_REQUIRED__) && !defined(__ENVIRONMENT_MAC_OS_X_VERSION_MIN_REQUIRED__) && \
      !defined(__ENVIRONMENT_TV_OS_VERSION_MIN_REQUIRED__) && !defined(__ENVIRONMENT_DRIVERKIT_VERSION_MIN_REQUIRED__)
/* xrOS: the compiler defines only the general macro (LLVM's OSTargets.cpp) */
#define TARGET_OS_OSX            0
#define TARGET_OS_IPHONE         1
#define TARGET_OS_IOS            0
#define TARGET_OS_WATCH          0
#define TARGET_OS_VISION         1
#define TARGET_OS_XR             1
#else
/* macOS */
#define TARGET_OS_OSX            1
#define TARGET_OS_IPHONE         0
#define TARGET_OS_IOS            0
#define TARGET_OS_WATCH          0
#define TARGET_OS_VISION         0
#define TARGET_OS_XR             0
#endif
#if defined(__APPLE_EMBEDDED_SIMULATOR__)
#define TARGET_OS_SIMULATOR      1
#define TARGET_OS_EMBEDDED       0
#elif TARGET_OS_OSX
#define TARGET_OS_SIMULATOR      0
#define TARGET_OS_EMBEDDED       0
#else
#define TARGET_OS_SIMULATOR      0
#define TARGET_OS_EMBEDDED       1
#endif
#ifndef TARGET_OS_TV
#define TARGET_OS_TV             0
#endif
#define TARGET_OS_MACCATALYST    0
#define TARGET_OS_DRIVERKIT      0
#define TARGET_OS_EXCLAVEKIT     0
#define TARGET_OS_BRIDGE         0
#define TARGET_IPHONE_SIMULATOR  TARGET_OS_SIMULATOR

/* CPU */
#define TARGET_CPU_PPC           0
#define TARGET_CPU_PPC64         0
#define TARGET_CPU_68K           0
#define TARGET_CPU_MIPS          0
#define TARGET_CPU_SPARC         0
#define TARGET_CPU_ALPHA         0
#if defined(__x86_64__)
#define TARGET_CPU_X86           0
#define TARGET_CPU_X86_64        1
#define TARGET_CPU_ARM           0
#define TARGET_CPU_ARM64         0
#define TARGET_RT_64_BIT         1
#elif defined(__i386__)
#define TARGET_CPU_X86           1
#define TARGET_CPU_X86_64        0
#define TARGET_CPU_ARM           0
#define TARGET_CPU_ARM64         0
#define TARGET_RT_64_BIT         0
#elif defined(__arm64__) || defined(__aarch64__)
#define TARGET_CPU_X86           0
#define TARGET_CPU_X86_64        0
#define TARGET_CPU_ARM           0
#define TARGET_CPU_ARM64         1
#if defined(__LP64__)
#define TARGET_RT_64_BIT         1
#else
/* arm64_32 (watchOS): 64-bit CPU, 32-bit pointers */
#define TARGET_RT_64_BIT         0
#endif
#elif defined(__arm__)
#define TARGET_CPU_X86           0
#define TARGET_CPU_X86_64        0
#define TARGET_CPU_ARM           1
#define TARGET_CPU_ARM64         0
#define TARGET_RT_64_BIT         0
#else
#error unsupported target CPU
#endif

/* runtime */
#define TARGET_RT_LITTLE_ENDIAN  1
#define TARGET_RT_BIG_ENDIAN     0
#define TARGET_RT_MAC_CFM        0
#define TARGET_RT_MAC_MACHO      1

#endif /* __TARGETCONDITIONALS__ */
