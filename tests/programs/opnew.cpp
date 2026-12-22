// SPDX-License-Identifier: 0BSD
// A program replaces operator new and operator delete.  The operator new[] and delete[]
// of the C++ library call the scalar operators, and must reach the replacements: ld64 and
// ld64.lld only arrange that if the stub lists the operators as weak-symbols.
#include <cstdio>
#include <cstdlib>
#include <new>

static int news, deletes;

#if __cplusplus >= 201103L
void *operator new(std::size_t n) {
#else
void *operator new(std::size_t n) throw(std::bad_alloc) {
#endif
  news++;
  void *p = std::malloc(n ? n : 1);
  if (!p) std::abort();
  return p;
}

void operator delete(void *p) throw() {
  deletes++;
  std::free(p);
}

int main() {
  void *p = ::operator new[](16);
  ::operator delete[](p);
  std::printf("replaced operator new: %d, operator delete: %d\n", news, deletes);
  return news == 1 && deletes == 1 ? 0 : 1;
}
