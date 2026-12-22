/* SPDX-License-Identifier: 0BSD */
/* Calls that Clang makes for the Darwin C library: pow(10, x) becomes
   __exp10, sin and cos of the same value become __sincos_stret, __sinpi and
   __cospi of the same value become __sincospi_stret. */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>

#ifndef __i386__
static int near(double a, double b, double eps) { return fabs(a - b) <= eps * (1 + fabs(b)); }

/* sin and cos differ for most of these values, so swapped results are found */
static int check_pi(void) {
  static const double values[] = {-1.8, -0.7, -0.1, 0, 0.1, 0.2, 0.3, 0.6, 0.9, 1.2, 1.7, 2.3};
  int bad = 0;
  unsigned i;
  for (i = 0; i < sizeof(values) / sizeof(values[0]); i++) {
    volatile double vx = values[i];
    volatile float vf = (float)vx;
    double x = vx, p = x * M_PI, s, c;
    float f = vf, sf, cf;
    double pf = (double)f * M_PI;
    double sp = __sinpi(x), cp = __cospi(x);
    float spf = __sinpif(f), cpf = __cospif(f);
    int ok = near(sp, sin(p), 1e-13) && near(cp, cos(p), 1e-13) && near(spf, sin(pf), 1e-5) && near(cpf, cos(pf), 1e-5);
    ok = ok && near(__tanpi(x), tan(p), 1e-12) && near(__tanpif(f), tan(pf), 1e-4);
    __sincospi(x, &s, &c);
    __sincospif(f, &sf, &cf);
    ok = ok && near(s, sin(p), 1e-13) && near(c, cos(p), 1e-13) && near(sf, sin(pf), 1e-5) && near(cf, cos(pf), 1e-5);
    __sincos(x, &s, &c);
    __sincosf(f, &sf, &cf);
    ok = ok && near(s, sin(x), 1e-13) && near(c, cos(x), 1e-13) && near(sf, sin((double)f), 1e-5) && near(cf, cos((double)f), 1e-5);
    if (!ok) {
      printf("wrong result for %g\n", x);
      bad = 1;
    }
  }
  return bad;
}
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
  if (check_pi())
    return 1;
#endif
  return a > 99.0 && a < 101.0 ? 0 : 1;
}
