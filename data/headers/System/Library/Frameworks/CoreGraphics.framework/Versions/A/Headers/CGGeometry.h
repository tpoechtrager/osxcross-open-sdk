/*
 * SPDX-License-Identifier: 0BSD
 *
 * CoreGraphics/CGGeometry.h -- points, sizes, vectors and rectangles.
 *
 * Written for the osxcross open SDK; not taken from any other header.
 * CoreGraphics has no open source release.  Every name and value here has
 * a public source, listed in docs/SOURCES.md of the generator:
 *   - the types and their fields, the constants, the functions and the
 *     macOS release that brought each of them: Apple's documentation
 *     (developer.apple.com/documentation/coregraphics and
 *     developer.apple.com/documentation/corefoundation, the C declaration
 *     of every name);
 *   - the order of the fields: the memberwise initializers in the same
 *     documentation; also swift-corelibs-foundation,
 *     Sources/Foundation/NSGeometry.swift (CGPoint, CGSize, CGRect), and
 *     Swift's stdlib/public/Darwin/CoreGraphics/CoreGraphics.swift
 *     (CGVector);
 *   - the values of CGRectEdge: swift-corelibs-foundation, NSGeometry.swift.
 * The functions that take a CGAffineTransform are left out: the SDK does
 * not declare that type.
 */
#ifndef _COREGRAPHICS_CGGEOMETRY_H_
#define _COREGRAPHICS_CGGEOMETRY_H_

#include <sys/cdefs.h>
#include <stdbool.h>
#include <stdint.h>
#include <os/availability.h>
#include <CoreFoundation/CFBase.h>
#include <CoreFoundation/CFDictionary.h>
#include <CoreGraphics/CGBase.h>

__BEGIN_DECLS

struct CGPoint {
  CGFloat x;
  CGFloat y;
};
typedef struct CGPoint CGPoint;

struct CGSize {
  CGFloat width;
  CGFloat height;
};
typedef struct CGSize CGSize;

struct CGVector {
  CGFloat dx;
  CGFloat dy;
};
typedef struct CGVector CGVector;

struct CGRect {
  CGPoint origin;
  CGSize size;
};
typedef struct CGRect CGRect;

typedef CF_ENUM(uint32_t, CGRectEdge) {
  CGRectMinXEdge = 0,
  CGRectMinYEdge = 1,
  CGRectMaxXEdge = 2,
  CGRectMaxYEdge = 3
};

CF_EXPORT const CGPoint CGPointZero API_AVAILABLE(macos(10.0));
CF_EXPORT const CGSize CGSizeZero API_AVAILABLE(macos(10.0));
CF_EXPORT const CGRect CGRectZero API_AVAILABLE(macos(10.0));
CF_EXPORT const CGRect CGRectNull API_AVAILABLE(macos(10.0));
CF_EXPORT const CGRect CGRectInfinite API_AVAILABLE(macos(10.4));

CF_INLINE CGPoint CGPointMake(CGFloat x, CGFloat y) {
  CGPoint point;
  point.x = x;
  point.y = y;
  return point;
}

CF_INLINE CGSize CGSizeMake(CGFloat width, CGFloat height) {
  CGSize size;
  size.width = width;
  size.height = height;
  return size;
}

CF_INLINE CGVector CGVectorMake(CGFloat dx, CGFloat dy) {
  CGVector vector;
  vector.dx = dx;
  vector.dy = dy;
  return vector;
}

CF_INLINE CGRect CGRectMake(CGFloat x, CGFloat y, CGFloat width, CGFloat height) {
  CGRect rect;
  rect.origin = CGPointMake(x, y);
  rect.size = CGSizeMake(width, height);
  return rect;
}

CF_EXPORT CGFloat CGRectGetMinX(CGRect rect) API_AVAILABLE(macos(10.0));
CF_EXPORT CGFloat CGRectGetMidX(CGRect rect) API_AVAILABLE(macos(10.0));
CF_EXPORT CGFloat CGRectGetMaxX(CGRect rect) API_AVAILABLE(macos(10.0));
CF_EXPORT CGFloat CGRectGetMinY(CGRect rect) API_AVAILABLE(macos(10.0));
CF_EXPORT CGFloat CGRectGetMidY(CGRect rect) API_AVAILABLE(macos(10.0));
CF_EXPORT CGFloat CGRectGetMaxY(CGRect rect) API_AVAILABLE(macos(10.0));
CF_EXPORT CGFloat CGRectGetWidth(CGRect rect) API_AVAILABLE(macos(10.0));
CF_EXPORT CGFloat CGRectGetHeight(CGRect rect) API_AVAILABLE(macos(10.0));

CF_EXPORT bool CGPointEqualToPoint(CGPoint point1, CGPoint point2) API_AVAILABLE(macos(10.0));
CF_EXPORT bool CGSizeEqualToSize(CGSize size1, CGSize size2) API_AVAILABLE(macos(10.0));
CF_EXPORT bool CGRectEqualToRect(CGRect rect1, CGRect rect2) API_AVAILABLE(macos(10.0));

CF_EXPORT bool CGRectIsEmpty(CGRect rect) API_AVAILABLE(macos(10.0));
CF_EXPORT bool CGRectIsNull(CGRect rect) API_AVAILABLE(macos(10.0));
CF_EXPORT bool CGRectIsInfinite(CGRect rect) API_AVAILABLE(macos(10.4));

CF_EXPORT bool CGRectContainsPoint(CGRect rect, CGPoint point) API_AVAILABLE(macos(10.0));
CF_EXPORT bool CGRectContainsRect(CGRect rect1, CGRect rect2) API_AVAILABLE(macos(10.0));
CF_EXPORT bool CGRectIntersectsRect(CGRect rect1, CGRect rect2) API_AVAILABLE(macos(10.0));

CF_EXPORT CGRect CGRectStandardize(CGRect rect) API_AVAILABLE(macos(10.0));
CF_EXPORT CGRect CGRectIntegral(CGRect rect) API_AVAILABLE(macos(10.0));
CF_EXPORT CGRect CGRectInset(CGRect rect, CGFloat dx, CGFloat dy) API_AVAILABLE(macos(10.0));
CF_EXPORT CGRect CGRectOffset(CGRect rect, CGFloat dx, CGFloat dy) API_AVAILABLE(macos(10.0));
CF_EXPORT CGRect CGRectUnion(CGRect r1, CGRect r2) API_AVAILABLE(macos(10.0));
CF_EXPORT CGRect CGRectIntersection(CGRect r1, CGRect r2) API_AVAILABLE(macos(10.0));
CF_EXPORT void CGRectDivide(CGRect rect, CGRect *slice, CGRect *remainder, CGFloat amount, CGRectEdge edge)
  API_AVAILABLE(macos(10.0));

/* the caller releases the dictionary */
CF_EXPORT CFDictionaryRef CGPointCreateDictionaryRepresentation(CGPoint point) API_AVAILABLE(macos(10.5));
CF_EXPORT CFDictionaryRef CGSizeCreateDictionaryRepresentation(CGSize size) API_AVAILABLE(macos(10.5));
CF_EXPORT CFDictionaryRef CGRectCreateDictionaryRepresentation(CGRect rect) API_AVAILABLE(macos(10.5));

CF_EXPORT bool CGPointMakeWithDictionaryRepresentation(CFDictionaryRef dict, CGPoint *point) API_AVAILABLE(macos(10.5));
CF_EXPORT bool CGSizeMakeWithDictionaryRepresentation(CFDictionaryRef dict, CGSize *size) API_AVAILABLE(macos(10.5));
CF_EXPORT bool CGRectMakeWithDictionaryRepresentation(CFDictionaryRef dict, CGRect *rect) API_AVAILABLE(macos(10.5));

__END_DECLS

#endif /* _COREGRAPHICS_CGGEOMETRY_H_ */
