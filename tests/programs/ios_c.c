/* iOS, watchOS and xrOS SDKs (--platform iphoneos, watchos, xros and the simulators; tests/platform-check.sh passes -DEXPECT_TARGET): stdio, pthread, dispatch, malloc, TargetConditionals */
#include <TargetConditionals.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <pthread.h>
#include <dispatch/dispatch.h>
#include <malloc/malloc.h>

#ifndef EXPECT_TARGET
#define EXPECT_TARGET TARGET_OS_IOS
#endif
#if !(EXPECT_TARGET) || TARGET_OS_OSX || !TARGET_OS_IPHONE
#error "not the expected target"
#endif

static void *worker(void *a) { *(int *)a = 42; return NULL; }

int main(void) {
  int v = 0;
  pthread_t t;
  pthread_create(&t, NULL, worker, &v);
  pthread_join(t, NULL);
  char *m = malloc(100);
  size_t sz = malloc_size(m);
  dispatch_semaphore_t s = dispatch_semaphore_create(0);
  dispatch_async(dispatch_get_global_queue(0, 0), ^{ dispatch_semaphore_signal(s); });
  dispatch_semaphore_wait(s, DISPATCH_TIME_FOREVER);
  printf("v=%d size=%zu simulator=%d\n", v, sz, TARGET_OS_SIMULATOR);
  free(m);
  return 0;
}
