/* iOS, watchOS and xrOS SDKs: tests/platform-check.sh compiles this file for the target and expects an error:
   Libc marks system() with __IOS_PROHIBITED and __WATCHOS_PROHIBITED, and pthread_jit_write_freeze_callbacks_np()
   with __API_UNAVAILABLE(tvos, watchos, driverkit, visionos).  xrOS has no __VISIONOS_PROHIBITED macro.  With
   -DPROHIBITED_FORK: fork(), which <unistd.h> marks with __TVOS_PROHIBITED and __WATCHOS_PROHIBITED. */
#include <TargetConditionals.h>
#include <pthread.h>
#include <stdlib.h>
#include <unistd.h>

int main(void) {
#if defined(PROHIBITED_FORK)
  fork();
#elif TARGET_OS_VISION
  pthread_jit_write_freeze_callbacks_np();
#else
  system("true");
#endif
  return 0;
}
