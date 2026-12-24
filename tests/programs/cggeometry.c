/* SPDX-License-Identifier: 0BSD */
/* CoreGraphics/CGBase.h and CGGeometry.h: the types, the inline functions, the constants and every
   exported function.  Built as C and as C++, and included by cggeometry.m (Objective-C). */
#include <CoreGraphics/CGBase.h>
#include <CoreGraphics/CGGeometry.h>
#include <CoreFoundation/CoreFoundation.h>
#include <float.h>
#include <stddef.h>
#include <stdio.h>

static int bad;
#define CHECK(cond) do { if (!(cond)) { printf("line %d: %s\n", __LINE__, #cond); bad++; } } while (0)

static int rect_is(CGRect r, double x, double y, double w, double h) {
  return r.origin.x == x && r.origin.y == y && r.size.width == w && r.size.height == h;
}

static int check_cggeometry(void) {
  struct CGPoint p = CGPointMake(1, 2);
  struct CGSize s = CGSizeMake(30, 40);
  struct CGVector v = CGVectorMake(5, 6);
  struct CGRect r = CGRectMake(1, 2, 30, 40), slice, rest;
  CGRectEdge edge = CGRectMinXEdge;
  CGFLOAT_TYPE f = CGFLOAT_MAX;

  CHECK(CGFLOAT_IS_DOUBLE == (sizeof(CGFloat) == sizeof(double)));
  CHECK(sizeof(CGFloat) == sizeof(void *) && f == CGFLOAT_MAX && CGFLOAT_MIN > 0);
  CHECK(sizeof(CGRect) == 4 * sizeof(CGFloat) && offsetof(CGRect, size) == 2 * sizeof(CGFloat));
  CHECK(sizeof(CGVector) == 2 * sizeof(CGFloat) && sizeof(CGRectEdge) == 4);
  CHECK(p.x == 1 && p.y == 2 && s.width == 30 && s.height == 40 && v.dx == 5 && v.dy == 6);
  CHECK(rect_is(r, 1, 2, 30, 40));

  CHECK(CGPointEqualToPoint(CGPointZero, CGPointMake(0, 0)) && !CGPointEqualToPoint(p, CGPointZero));
  CHECK(CGSizeEqualToSize(CGSizeZero, CGSizeMake(0, 0)) && !CGSizeEqualToSize(s, CGSizeZero));
  CHECK(CGRectEqualToRect(CGRectZero, CGRectMake(0, 0, 0, 0)) && !CGRectEqualToRect(r, CGRectZero));
  CHECK(CGRectIsNull(CGRectNull) && !CGRectIsNull(r));
  CHECK(CGRectIsInfinite(CGRectInfinite) && !CGRectIsInfinite(r));
  CHECK(CGRectIsEmpty(CGRectZero) && !CGRectIsEmpty(r));

  CHECK(CGRectGetMinX(r) == 1 && CGRectGetMidX(r) == 16 && CGRectGetMaxX(r) == 31);
  CHECK(CGRectGetMinY(r) == 2 && CGRectGetMidY(r) == 22 && CGRectGetMaxY(r) == 42);
  CHECK(CGRectGetWidth(r) == 30 && CGRectGetHeight(r) == 40);

  CHECK(rect_is(CGRectStandardize(CGRectMake(31, 42, -30, -40)), 1, 2, 30, 40));
  CHECK(rect_is(CGRectIntegral(CGRectMake(1.5, 2.5, 3, 4)), 1, 2, 4, 5));
  CHECK(rect_is(CGRectInset(r, 5, 10), 6, 12, 20, 20));
  CHECK(rect_is(CGRectOffset(r, 5, 10), 6, 12, 30, 40));
  CHECK(rect_is(CGRectUnion(r, CGRectMake(0, 0, 10, 10)), 0, 0, 31, 42));
  CHECK(rect_is(CGRectIntersection(r, CGRectMake(0, 0, 10, 10)), 1, 2, 9, 8));
  CHECK(CGRectIsNull(CGRectIntersection(r, CGRectMake(100, 100, 1, 1))));
  CHECK(CGRectContainsPoint(r, CGPointMake(10, 10)) && !CGRectContainsPoint(r, CGPointZero));
  CHECK(CGRectContainsRect(r, CGRectInset(r, 1, 1)) && !CGRectContainsRect(CGRectInset(r, 1, 1), r));
  CHECK(CGRectIntersectsRect(r, CGRectMake(0, 0, 10, 10)) && !CGRectIntersectsRect(r, CGRectMake(100, 100, 1, 1)));

  /* the names of the edges must have the values that the library uses */
  CGRectDivide(r, &slice, &rest, 10, edge);
  CHECK(rect_is(slice, 1, 2, 10, 40) && rect_is(rest, 11, 2, 20, 40));
  CGRectDivide(r, &slice, &rest, 10, CGRectMinYEdge);
  CHECK(rect_is(slice, 1, 2, 30, 10) && rect_is(rest, 1, 12, 30, 30));
  CGRectDivide(r, &slice, &rest, 10, CGRectMaxXEdge);
  CHECK(rect_is(slice, 21, 2, 10, 40) && rect_is(rest, 1, 2, 20, 40));
  CGRectDivide(r, &slice, &rest, 10, CGRectMaxYEdge);
  CHECK(rect_is(slice, 1, 32, 30, 10) && rect_is(rest, 1, 2, 30, 30));

  CFDictionaryRef dp = CGPointCreateDictionaryRepresentation(p);
  CFDictionaryRef ds = CGSizeCreateDictionaryRepresentation(s);
  CFDictionaryRef dr = CGRectCreateDictionaryRepresentation(r);
  CGPoint p2 = CGPointZero;
  CGSize s2 = CGSizeZero;
  CGRect r2 = CGRectZero;
  CHECK(dp && CGPointMakeWithDictionaryRepresentation(dp, &p2) && CGPointEqualToPoint(p, p2));
  CHECK(ds && CGSizeMakeWithDictionaryRepresentation(ds, &s2) && CGSizeEqualToSize(s, s2));
  CHECK(dr && CGRectMakeWithDictionaryRepresentation(dr, &r2) && CGRectEqualToRect(r, r2));
  if (dp) CFRelease(dp);
  if (ds) CFRelease(ds);
  if (dr) CFRelease(dr);

  printf("cggeometry: %d failed\n", bad);
  return bad != 0;
}

#ifndef __OBJC__
int main(void) { return check_cggeometry(); }
#endif
