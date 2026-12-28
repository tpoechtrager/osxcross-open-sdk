// iOS, watchOS and xrOS SDKs: libc++ with <string>, <vector>, <thread>
#include <string>
#include <vector>
#include <thread>
#include <iostream>

int main() {
  std::vector<std::string> v{"a", "b"};
  std::thread t([&] { v.push_back("c"); });
  t.join();
  std::cout << v.size() << "\n";
  return 0;
}
