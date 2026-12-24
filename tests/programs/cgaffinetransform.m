/* SPDX-License-Identifier: 0BSD */
/* the checks of cgaffinetransform.c in Objective-C, and the type as argument, result and property of a class */
#import <objc/NSObject.h>
#include "cgaffinetransform.c"

@interface Layer : NSObject {
  CGAffineTransform _transform;
}
@property (nonatomic) CGAffineTransform transform;
- (CGAffineTransform)transformBefore:(CGAffineTransform)other;
@end

@implementation Layer
@synthesize transform = _transform;
- (CGAffineTransform)transformBefore:(CGAffineTransform)other { return CGAffineTransformConcat(_transform, other); }
@end

int main(void) {
  Layer *layer = [[Layer alloc] init];
  layer.transform = CGAffineTransformMakeTranslation(10, 20);
  CHECK(is(layer.transform, 1, 0, 0, 1, 10, 20));
  CHECK(is([layer transformBefore:CGAffineTransformMakeScale(2, 3)], 2, 0, 0, 3, 20, 60));
  return check_cgaffinetransform();
}
