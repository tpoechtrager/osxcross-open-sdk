/* SPDX-License-Identifier: 0BSD */
/* Calls that Clang makes for the Darwin C library: pow(10, x) becomes
   __exp10, sin and cos of the same value become __sincos_stret, __sinpi and
   __cospi of the same value become __sincospi_stret. */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>

#ifndef __i386__
static int near(double a, double b) { return a > b - 1e-6 && a < b + 1e-6; }
#endif

int main(int argc, char **argv) {
  volatile double x = argc > 1 ? atof(argv[1]) : 2.0;
  volatile float f = (float)x;
  double a = pow(10.0, x);
  float b = powf(10.0f, f);
  double s = sin(x), c = cos(x);
  float sf = sinf(f), cf = cosf(f);
  printf("%g %g %g %g %g %g\n", a, (double)b, s, c, (double)sf, (double)cf);
#ifndef __i386__
  {
    double q = x / 8, sp = __sinpi(q), cp = __cospi(q), sp2, cp2;
    float qf = f / 8, spf = __sinpif(qf), cpf = __cospif(qf), spf2, cpf2;
    double s2, c2;
    float sf2, cf2;
    __sincos(x, &s2, &c2);
    __sincosf(f, &sf2, &cf2);
    if (!(near(s2, s) && near(c2, c) && near(sf2, sf) && near(cf2, cf)))
      return 1;
    __sincospi(x / 4, &sp2, &cp2);
    __sincospif(f / 4, &spf2, &cpf2);
    printf("%g %g %g %g %g %g %g %g\n", sp, cp, (double)spf, (double)cpf, sp2, cp2, (double)spf2, (double)cpf2);
    if (argc < 2 && !(near(sp, M_SQRT1_2) && near(cp, M_SQRT1_2) && near(spf, M_SQRT1_2) && near(cpf, M_SQRT1_2) &&
                      near(sp2, 1) && near(cp2, 0) && near(spf2, 1) && near(cpf2, 0) &&
                      near(__tanpi(q), 1) && near(__tanpif(qf), 1)))
      return 1;
  }
#endif
  return a > 99.0 && a < 101.0 ? 0 : 1;
}
