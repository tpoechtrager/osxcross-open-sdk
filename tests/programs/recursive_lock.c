/* SPDX-License-Identifier: 0BSD */
/* The recursive os_unfair_lock of libplatform (private/os/lock_private.h, macOS 10.14, iOS 12.0): private functions
   that ThreadSanitizer of compiler-rt intercepts.  No header of the SDK declares them, so the program does. */
#include <os/lock.h>
#include <stdbool.h>
#include <stdint.h>

typedef struct {
  os_unfair_lock lock;
  uint32_t count;
} recursive_lock;

extern void os_unfair_recursive_lock_lock_with_options(recursive_lock *, uint32_t);
extern bool os_unfair_recursive_lock_trylock(recursive_lock *);
extern void os_unfair_recursive_lock_unlock(recursive_lock *);

int main(void) {
  recursive_lock l = { OS_UNFAIR_LOCK_INIT, 0 };
  os_unfair_recursive_lock_lock_with_options(&l, 0);
  if (!os_unfair_recursive_lock_trylock(&l)) return 1;
  os_unfair_recursive_lock_unlock(&l);
  os_unfair_recursive_lock_unlock(&l);
  return 0;
}
