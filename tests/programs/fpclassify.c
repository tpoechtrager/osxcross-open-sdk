/* SPDX-License-Identifier: 0BSD */
/* fpclassify for each type.  On arm64 the result must come from the compiler: the array sizes
   are only constant without a call of __fpclassify, __fpclassifyf or __fpclassifyl (in C++,
   libc++ has its own fpclassify).  Built as C and as C++. */
#include <float.h>
#include <math.h>
#include <stdio.h>

#if defined(__arm64__) && !defined(__cplusplus)
typedef char zero_is_constant[__builtin_constant_p(fpclassify(0.0)) ? 1 : -1];
typedef char double_is_constant[__builtin_constant_p(fpclassify(1.0)) ? 1 : -1];
typedef char float_is_constant[__builtin_constant_p(fpclassify(1.0f)) ? 1 : -1];
typedef char long_double_is_constant[__builtin_constant_p(fpclassify(1.0L)) ? 1 : -1];
#endif

int main(void) {
  volatile double zero = 0, one = 1, small = DBL_MIN;
  volatile float zerof = 0, onef = 1, smallf = FLT_MIN;
  volatile long double zerol = 0, onel = 1, smalll = LDBL_MIN;
  int ok = fpclassify(zero) == FP_ZERO && fpclassify(-zero) == FP_ZERO && fpclassify(one) == FP_NORMAL &&
           fpclassify(small / 2) == FP_SUBNORMAL && fpclassify(one / zero) == FP_INFINITE &&
           fpclassify(-one / zero) == FP_INFINITE && fpclassify(zero / zero) == FP_NAN;
  ok = ok && fpclassify(zerof) == FP_ZERO && fpclassify(onef) == FP_NORMAL && fpclassify(smallf / 2) == FP_SUBNORMAL &&
       fpclassify(onef / zerof) == FP_INFINITE && fpclassify(zerof / zerof) == FP_NAN;
  ok = ok && fpclassify(zerol) == FP_ZERO && fpclassify(onel) == FP_NORMAL && fpclassify(smalll / 2) == FP_SUBNORMAL &&
       fpclassify(onel / zerol) == FP_INFINITE && fpclassify(zerol / zerol) == FP_NAN;
  puts(ok ? "fpclassify ok" : "wrong result of fpclassify");
  return !ok;
}
