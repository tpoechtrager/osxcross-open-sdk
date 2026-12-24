/*
 * SPDX-License-Identifier: 0BSD
 *
 * CoreGraphics/CGBase.h -- the floating-point type of Core Graphics.
 *
 * Written for the osxcross open SDK; not taken from any other header.
 * CoreGraphics has no open source release.  Every name and value here has
 * a public source, listed in docs/SOURCES.md of the generator:
 *   - CGFloat, the names of the macros and the values of CGFLOAT_MIN and
 *     CGFLOAT_MAX: Apple's documentation
 *     (developer.apple.com/documentation/corefoundation/cgfloat-c.typealias
 *     and the page of each macro);
 *   - CGFloat on 32-bit CPUs: also swift-corelibs-foundation,
 *     Sources/Foundation/CGFloat.swift;
 *   - the values of the other macros: GNUstep's libs-opal,
 *     Headers/CoreGraphics/CGBase.h.
 * CGFLOAT_EPSILON is left out: no public source gives its value.
 */
#ifndef _COREGRAPHICS_CGBASE_H_
#define _COREGRAPHICS_CGBASE_H_

#include <float.h>

/* another header may have declared CGFloat before */
#ifndef CGFLOAT_DEFINED

#ifdef __LP64__
#define CGFLOAT_IS_DOUBLE 1
#else
#define CGFLOAT_IS_DOUBLE 0
#endif

#if CGFLOAT_IS_DOUBLE
typedef double CGFloat;
#define CGFLOAT_TYPE double
#define CGFLOAT_MAX DBL_MAX
#define CGFLOAT_MIN DBL_MIN
#else
typedef float CGFloat;
#define CGFLOAT_TYPE float
#define CGFLOAT_MAX FLT_MAX
#define CGFLOAT_MIN FLT_MIN
#endif

#define CGFLOAT_DEFINED 1
#endif

#endif /* _COREGRAPHICS_CGBASE_H_ */
