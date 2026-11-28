// C++98 with libstdc++ (-stdlib=libstdc++): the SDKs of macOS 10.9 to 10.13 have its headers and stub.
#include <iostream>
#include <string>
#include <map>
#include <vector>
#include <stdexcept>
#include <sstream>
#include <algorithm>

struct Thing { std::string name; int v; };

int main() {
  std::vector<int> v;
  v.push_back(5); v.push_back(3); v.push_back(9);
  std::sort(v.begin(), v.end());
  std::map<std::string, Thing> m;
  Thing a = {"alpha", v[0]}, b = {"beta", v[2]};
  m["a"] = a; m["b"] = b;
  std::ostringstream os;
  for (std::map<std::string, Thing>::iterator i = m.begin(); i != m.end(); ++i)
    os << i->first << "=" << i->second.name << ":" << i->second.v << " ";
  std::cout << os.str() << std::endl;
  try { throw std::runtime_error("boom"); }
  catch (const std::exception &e) { std::cout << "caught " << e.what() << std::endl; }
  return 0;
}
