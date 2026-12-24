/*
 * SPDX-License-Identifier: 0BSD
 *
 * CoreGraphics/CGAffineTransform.h -- affine transforms of points, sizes and
 * rectangles.
 *
 * Written for the osxcross open SDK; not taken from any other header.
 * CoreGraphics has no open source release.  Every name here has a public
 * source, listed in docs/SOURCES.md of the generator:
 *   - the types and their fields, the constant, the functions and the macOS
 *     release that brought each of them: Apple's documentation
 *     (developer.apple.com/documentation/coregraphics and
 *     developer.apple.com/documentation/corefoundation, the C declaration
 *     of every name);
 *   - the order of the fields: the memberwise initializers in the same
 *     documentation; that of CGAffineTransform also in GNUstep's libs-opal,
 *     Headers/CoreGraphics/CGAffineTransform.h.
 */
#ifndef _COREGRAPHICS_CGAFFINETRANSFORM_H_
#define _COREGRAPHICS_CGAFFINETRANSFORM_H_

#include <sys/cdefs.h>
#include <stdbool.h>
#include <os/availability.h>
#include <CoreFoundation/CFBase.h>
#include <CoreGraphics/CGBase.h>
#include <CoreGraphics/CGGeometry.h>

__BEGIN_DECLS

struct CGAffineTransform {
  CGFloat a, b;
  CGFloat c, d;
  CGFloat tx, ty;
};
typedef struct CGAffineTransform CGAffineTransform;

struct CGAffineTransformComponents {
  CGSize scale;
  CGFloat horizontalShear;
  CGFloat rotation;
  CGVector translation;
};
typedef struct CGAffineTransformComponents CGAffineTransformComponents;

CF_EXPORT const CGAffineTransform CGAffineTransformIdentity API_AVAILABLE(macos(10.0));

CF_EXPORT CGAffineTransform CGAffineTransformMake(CGFloat a, CGFloat b, CGFloat c, CGFloat d, CGFloat tx, CGFloat ty)
  API_AVAILABLE(macos(10.0));
CF_EXPORT CGAffineTransform CGAffineTransformMakeTranslation(CGFloat tx, CGFloat ty) API_AVAILABLE(macos(10.0));
CF_EXPORT CGAffineTransform CGAffineTransformMakeScale(CGFloat sx, CGFloat sy) API_AVAILABLE(macos(10.0));
CF_EXPORT CGAffineTransform CGAffineTransformMakeRotation(CGFloat angle) API_AVAILABLE(macos(10.0));

CF_EXPORT CGAffineTransform CGAffineTransformTranslate(CGAffineTransform t, CGFloat tx, CGFloat ty) API_AVAILABLE(macos(10.0));
CF_EXPORT CGAffineTransform CGAffineTransformScale(CGAffineTransform t, CGFloat sx, CGFloat sy) API_AVAILABLE(macos(10.0));
CF_EXPORT CGAffineTransform CGAffineTransformRotate(CGAffineTransform t, CGFloat angle) API_AVAILABLE(macos(10.0));
CF_EXPORT CGAffineTransform CGAffineTransformInvert(CGAffineTransform t) API_AVAILABLE(macos(10.0));
CF_EXPORT CGAffineTransform CGAffineTransformConcat(CGAffineTransform t1, CGAffineTransform t2) API_AVAILABLE(macos(10.0));

CF_EXPORT bool CGAffineTransformIsIdentity(CGAffineTransform t) API_AVAILABLE(macos(10.4));
CF_EXPORT bool CGAffineTransformEqualToTransform(CGAffineTransform t1, CGAffineTransform t2) API_AVAILABLE(macos(10.4));

CF_EXPORT CGAffineTransform CGAffineTransformMakeWithComponents(CGAffineTransformComponents components)
  API_AVAILABLE(macos(13.0));
CF_EXPORT CGAffineTransformComponents CGAffineTransformDecompose(CGAffineTransform transform) API_AVAILABLE(macos(13.0));

CF_EXPORT CGPoint CGPointApplyAffineTransform(CGPoint point, CGAffineTransform t) API_AVAILABLE(macos(10.0));
CF_EXPORT CGSize CGSizeApplyAffineTransform(CGSize size, CGAffineTransform t) API_AVAILABLE(macos(10.0));
CF_EXPORT CGRect CGRectApplyAffineTransform(CGRect rect, CGAffineTransform t) API_AVAILABLE(macos(10.4));

__END_DECLS

#endif /* _COREGRAPHICS_CGAFFINETRANSFORM_H_ */
