/* SPDX-License-Identifier: 0BSD */
/* i386_get_ldt and i386_set_ldt of <i386/user_ldt.h>: libsyscall defines them for i386 and x86_64 (on arm64 the
   program only has to compile).  The calls read and write no entry (count 0), so they change nothing. */
#include <stdio.h>
#if defined(__i386__) || defined(__x86_64__)
#include <i386/user_ldt.h>
#endif

int main(void) {
#if defined(__i386__) || defined(__x86_64__)
  int got = i386_get_ldt(0, 0, 0);
  int set = i386_set_ldt(0, 0, 0);
  printf("i386_get_ldt %d, i386_set_ldt %d\n", got, set);
#else
  puts("ldt: nothing to do for this architecture");
#endif
  return 0;
}
