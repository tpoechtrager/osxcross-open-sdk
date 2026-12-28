#import <objc/NSObject.h>
#import <objc/runtime.h>
#include <stdio.h>

@interface Counter : NSObject { @public int n; }
- (void)bump;
+ (instancetype)make;
@end
@implementation Counter
+ (instancetype)make { return [[self alloc] init]; }
- (void)bump { n++; }
@end

/* Before iOS 5.0 the runtime has no pools of its own: @autoreleasepool needs NSAutoreleasePool of Foundation. */
#if defined(__ENVIRONMENT_IPHONE_OS_VERSION_MIN_REQUIRED__) && __ENVIRONMENT_IPHONE_OS_VERSION_MIN_REQUIRED__ < 50000
#define POOL
#else
#define POOL @autoreleasepool
#endif

int main(void) {
  POOL {
    Counter *c = [Counter make];
    for (int i = 0; i < 5; i++) [c bump];
    printf("objc counter %d class %s\n", c->n, class_getName([c class]));
    @try { @throw [Counter make]; } @catch (Counter *e) { printf("objc caught %s\n", object_getClassName(e)); }
  }
  return 0;
}
