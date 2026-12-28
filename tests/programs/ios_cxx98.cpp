// iOS 4.2 SDK: C++98 with libstdc++: exceptions in a pthread, locales, file streams, std::tr1 and the operators
// new and delete
#include <cstdio>
#include <fstream>
#include <iostream>
#include <list>
#include <locale>
#include <new>
#include <pthread.h>
#include <stdexcept>
#include <string>
#include <tr1/memory>
#include <typeinfo>

// a class of the program derived from an exception class of <stdexcept> needs that class's destructor and type
// information from libstdc++
template <class E> struct Mine : E { Mine() : E("mine") {} };

template <class E> static bool raise() {
  try {
    throw Mine<E>();
  } catch (const E &e) {
    return std::string(e.what()) == "mine";
  }
  return false;
}

struct Base { virtual ~Base() {} };
struct Derived : Base { int v; Derived() : v(7) {} };

static void *run(void *arg) {
  try {
    throw std::runtime_error("thread");
  } catch (const std::exception &e) {
    *static_cast<std::string *>(arg) = e.what();
  }
  return 0;
}

int main() {
  std::string s;
  pthread_t t;
  if (pthread_create(&t, 0, run, &s) || pthread_join(t, 0) || s != "thread")
    return 1;
  std::tr1::shared_ptr<Base> p(new Derived);
  Derived *d = dynamic_cast<Derived *>(p.get());
  if (!d || d->v != 7 || typeid(*p) != typeid(Derived))
    return 2;
  std::list<std::string> l(3, "x");
  l.sort();
  l.reverse();
  if (l.size() != 3 || !std::isdigit('4', std::locale()))
    return 3;
  std::ifstream f("/nonexistent");
  if (f)
    return 4;
  if (!raise<std::range_error>() || !raise<std::length_error>() || !raise<std::invalid_argument>() ||
      !raise<std::out_of_range>() || !raise<std::domain_error>() || !raise<std::overflow_error>() ||
      !raise<std::underflow_error>())
    return 5;
  int *n = new (std::nothrow) int[4];
  delete[] n;
  std::wcout << L"wide " << 1.5 << std::endl;
  std::cout << "ok " << s << std::endl;
  return 0;
}
