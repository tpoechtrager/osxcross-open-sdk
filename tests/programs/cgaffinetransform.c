/* SPDX-License-Identifier: 0BSD */
/* CoreGraphics/CoreGraphics.h: the affine transforms, with results that can be calculated by hand.
   A point (x, y) becomes (a x + c y + tx, b x + d y + ty).  Built as C and as C++, and included by
   cgaffinetransform.m (Objective-C). */
#include <CoreGraphics/CoreGraphics.h>
#include <Availability.h>
#include <stddef.h>
#include <stdio.h>

static int bad;
#define CHECK(cond) do { if (!(cond)) { printf("line %d: %s\n", __LINE__, #cond); bad++; } } while (0)

static int near(double x, double y) { return x - y < 1e-9 && y - x < 1e-9; }

static int is(CGAffineTransform t, double a, double b, double c, double d, double tx, double ty) {
  return near(t.a, a) && near(t.b, b) && near(t.c, c) && near(t.d, d) && near(t.tx, tx) && near(t.ty, ty);
}

static int check_cgaffinetransform(void) {
  const double right_angle = 1.57079632679489661923;
  struct CGAffineTransform t = CGAffineTransformMake(1, 2, 3, 4, 5, 6);
  CGAffineTransform move = CGAffineTransformMakeTranslation(10, 20);
  CGAffineTransform scale = CGAffineTransformMakeScale(2, 3);
  CGAffineTransform turn = CGAffineTransformMakeRotation(right_angle);
  CGPoint p;
  CGSize s;
  CGRect r;

  CHECK(sizeof(CGAffineTransform) == 6 * sizeof(CGFloat));
  CHECK(sizeof(CGAffineTransformComponents) == 6 * sizeof(CGFloat));
  CHECK(offsetof(CGAffineTransformComponents, translation) == 4 * sizeof(CGFloat));

  CHECK(is(t, 1, 2, 3, 4, 5, 6));
  CHECK(is(CGAffineTransformIdentity, 1, 0, 0, 1, 0, 0));
  CHECK(is(move, 1, 0, 0, 1, 10, 20));
  CHECK(is(scale, 2, 0, 0, 3, 0, 0));
  CHECK(is(turn, 0, 1, -1, 0, 0, 0));

  CHECK(CGAffineTransformIsIdentity(CGAffineTransformIdentity) && !CGAffineTransformIsIdentity(t));
  CHECK(CGAffineTransformEqualToTransform(t, CGAffineTransformMake(1, 2, 3, 4, 5, 6)));
  CHECK(!CGAffineTransformEqualToTransform(t, scale));

  /* the new operation comes before those of t */
  CHECK(is(CGAffineTransformTranslate(t, 10, 20), 1, 2, 3, 4, 75, 106));
  CHECK(is(CGAffineTransformScale(t, 2, 3), 2, 4, 9, 12, 5, 6));
  CHECK(is(CGAffineTransformRotate(t, right_angle), 3, 4, -1, -2, 5, 6));
  /* t1 comes before t2 */
  CHECK(is(CGAffineTransformConcat(move, scale), 2, 0, 0, 3, 20, 60));
  CHECK(is(CGAffineTransformConcat(scale, move), 2, 0, 0, 3, 10, 20));
  CHECK(is(CGAffineTransformInvert(t), -2, 1, 1.5, -0.5, 1, -2));

  p = CGPointApplyAffineTransform(CGPointMake(10, 20), t);
  CHECK(near(p.x, 75) && near(p.y, 106));
  s = CGSizeApplyAffineTransform(CGSizeMake(10, 20), t);
  CHECK(near(s.width, 70) && near(s.height, 100));
  r = CGRectApplyAffineTransform(CGRectMake(1, 2, 10, 20), CGAffineTransformTranslate(scale, 1, 1));
  CHECK(near(r.origin.x, 4) && near(r.origin.y, 9) && near(r.size.width, 20) && near(r.size.height, 60));

#if __MAC_OS_X_VERSION_MAX_ALLOWED >= 130000
  /* (NULL on a Mac before macOS 13.0: the program has a lower deployment target) */
  if (&CGAffineTransformMakeWithComponents != NULL && &CGAffineTransformDecompose != NULL) {
    CGAffineTransformComponents c;
    c.scale = CGSizeMake(2, 3);
    c.horizontalShear = 0;
    c.rotation = 0;
    c.translation = CGVectorMake(0, 0);
    CHECK(is(CGAffineTransformMakeWithComponents(c), 2, 0, 0, 3, 0, 0));
    c.scale = CGSizeMake(1, 1);
    c.translation = CGVectorMake(5, 6);
    CHECK(is(CGAffineTransformMakeWithComponents(c), 1, 0, 0, 1, 5, 6));
    c.translation = CGVectorMake(0, 0);
    c.rotation = right_angle;
    CHECK(is(CGAffineTransformMakeWithComponents(c), 0, 1, -1, 0, 0, 0));

    c = CGAffineTransformDecompose(scale);
    CHECK(near(c.scale.width, 2) && near(c.scale.height, 3) && near(c.horizontalShear, 0) && near(c.rotation, 0));
    c = CGAffineTransformDecompose(move);
    CHECK(near(c.translation.dx, 10) && near(c.translation.dy, 20));
    CHECK(is(CGAffineTransformMakeWithComponents(CGAffineTransformDecompose(t)), 1, 2, 3, 4, 5, 6));
  } else {
    printf("cgaffinetransform: no functions of macOS 13.0\n");
  }
#endif

  printf("cgaffinetransform: %d failed\n", bad);
  return bad != 0;
}

#ifndef __OBJC__
int main(void) { return check_cgaffinetransform(); }
#endif
