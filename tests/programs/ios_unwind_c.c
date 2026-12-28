/* A C frame between a C++ throw and its catch: compiled with -fexceptions, its cleanup runs while the stack is
   unwound (tests/platform-check.sh links this with ios_unwind.cpp). */
#include <stdio.h>

extern int cleanups;
extern void thrower(void);

static void cleanup(int *v) {
  cleanups += *v;
  printf("C cleanup %d\n", *v);
}

void c_frame(void) {
  __attribute__((cleanup(cleanup))) int v = 7;
  thrower();
  puts("not reached");
}
