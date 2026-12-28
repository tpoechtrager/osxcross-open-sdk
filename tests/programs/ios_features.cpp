// iOS, tvOS, watchOS and xrOS SDKs: exceptions, thread_local, iostream and std::this_thread::sleep_for
#include <chrono>
#include <iostream>
#include <stdexcept>
#include <string>
#include <thread>

#if __has_feature(cxx_thread_local)
static thread_local int counter = 1;
#else
// (32-bit iOS has thread_local from 9.0 on: Clang, lib/Basic/Targets/OSTargets.h)
static int counter = 1;
#endif

static void fail(const std::string &what) { throw std::runtime_error(what); }

int main() {
  std::thread t([] {
    counter += 41;
    std::cout << "thread " << counter << std::endl;
  });
  t.join();
  std::this_thread::sleep_for(std::chrono::milliseconds(1));
  try {
    fail("thrown");
  } catch (const std::exception &e) {
    std::cout << "caught " << e.what() << " main " << counter << std::endl;
    return 0;
  }
  return 1;
}
