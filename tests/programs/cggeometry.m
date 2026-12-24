/* SPDX-License-Identifier: 0BSD */
/* the checks of cggeometry.c in Objective-C, and the types as arguments, results and properties of a class */
#import <objc/NSObject.h>
#include "cggeometry.c"

@interface Box : NSObject {
  CGRect _frame;
}
@property (nonatomic) CGRect frame;
- (CGSize)sizeWithEdge:(CGRectEdge)edge amount:(CGFloat)amount;
@end

@implementation Box
@synthesize frame = _frame;
- (CGSize)sizeWithEdge:(CGRectEdge)edge amount:(CGFloat)amount {
  CGRect slice, rest;
  CGRectDivide(_frame, &slice, &rest, amount, edge);
  return slice.size;
}
@end

int main(void) {
  Box *box = [[Box alloc] init];
  box.frame = CGRectMake(1, 2, 30, 40);
  CHECK(CGRectEqualToRect(box.frame, CGRectMake(1, 2, 30, 40)));
  CHECK(CGSizeEqualToSize([box sizeWithEdge:CGRectMaxYEdge amount:10], CGSizeMake(30, 10)));
  return check_cggeometry();
}
