/* SPDX-License-Identifier: 0BSD */
/* The setters and getters that Clang makes for @property: objc_setProperty_atomic,
   objc_setProperty_nonatomic, their _copy variants and, for a C++ object,
   objc_copyCppObjectAtomic. */
#import <objc/NSObject.h>
#include <stdio.h>

struct Value {
  int n;
  Value(int i = 0) : n(i) {}
  Value(const Value &o) : n(o.n) {}
  Value &operator=(const Value &o) { n = o.n; return *this; }
};

@interface Item : NSObject { @public int copies; }
- (id)copyWithZone:(void *)zone;
@end
@implementation Item
- (id)copyWithZone:(void *)zone {
  Item *i = [[Item alloc] init];
  i->copies = copies + 1;
  return i;
}
@end

@interface Holder : NSObject
@property (atomic, retain) Item *ar;
@property (nonatomic, retain) Item *nr;
@property (atomic, copy) Item *ac;
@property (nonatomic, copy) Item *nc;
@property (atomic) Value v;
@end
@implementation Holder
@synthesize ar, nr, ac, nc, v;
@end

int main(void) {
  int ok;
  @autoreleasepool {
    Item *i = [[Item alloc] init];
    Holder *h = [[Holder alloc] init];
    h.ar = i;
    h.nr = i;
    h.ac = i;
    h.nc = i;
    h.v = Value(7);
    ok = h.ar == i && h.nr == i && h.ac != i && h.ac->copies == 1 && h.nc != i && h.nc->copies == 1 && h.v.n == 7;
    printf("properties %s\n", ok ? "ok" : "wrong");
  }
  return ok ? 0 : 1;
}
