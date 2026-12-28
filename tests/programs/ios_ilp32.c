/* ILP32 targets (arm64_32, armv7, armv7s, armv7k): tests/platform-check.sh compiles this file (-fsyntax-only); the types
   of the headers have the sizes of the ILP32 ABI, 64-bit integers and file offsets stay 64 bits wide.  The size of
   struct stat is computed from the fields of <sys/stat.h> with 4-byte time_t and long (dev 4, mode 2, nlink 2,
   ino 8, uid 4, gid 4, rdev 4, four timespecs of 8 bytes, size 8, blocks 8, blksize 4, flags 4, gen 4, lspare 4,
   qspare 16).  armv7 and armv7s align the 8-byte fields to 4 bytes, the other targets to 8. */
#include <sys/types.h>
#include <sys/stat.h>
#include <stdint.h>
#include <stddef.h>
#include <time.h>
#include <mach/mach.h>
#include <setjmp.h>

#define X(e) _Static_assert(e, #e);
X(sizeof(void *) == 4) X(sizeof(long) == 4) X(sizeof(size_t) == 4) X(sizeof(ptrdiff_t) == 4)
X(sizeof(intptr_t) == 4) X(sizeof(time_t) == 4) X(sizeof(vm_address_t) == 4) X(sizeof(mach_port_t) == 4)
X(sizeof(long long) == 8) X(sizeof(int64_t) == 8) X(sizeof(off_t) == 8) X(sizeof(ino_t) == 8)
X(sizeof(struct timespec) == 8)
// jmp_buf: _JBLEN of libplatform's include/setjmp.h
#if defined(__arm__) && !defined(__ARM_ARCH_7K__)
X(sizeof(jmp_buf) == 112)
X(sizeof(struct stat) == 108)
#else
X(sizeof(jmp_buf) == 192)
X(sizeof(struct stat) == 112)
X(__DARWIN_ONLY_64_BIT_INO_T == 1)
#endif
