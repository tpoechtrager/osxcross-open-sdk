// Unwinding through C++ and C frames (with ios_unwind_c.c): a destructor, a C cleanup and a rethrow; 32-bit ARM
// iOS does it with SjLj.
#include <cstdio>
#include <stdexcept>

extern "C" void c_frame(void);
extern "C" int cleanups;
int cleanups;

extern "C" void thrower(void) {
  struct Guard {
    ~Guard() {
      std::puts("destructor");
      cleanups += 1;
    }
  } guard;
  throw std::runtime_error("from C++");
}

int main() {
  try {
    try {
      c_frame();
    } catch (const std::logic_error &) {
      return 3;
    } catch (...) {
      std::puts("rethrow");
      throw;
    }
  } catch (const std::exception &e) {
    std::printf("caught %s, cleanups %d\n", e.what(), cleanups);
    return cleanups == 8 ? 0 : 1;
  }
  return 2;
}
