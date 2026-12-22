/* Link one string constant from each headerless framework (data/symbols/doc/). */
#include <CoreFoundation/CoreFoundation.h>
#include <stdio.h>

extern const CFStringRef kMIDIPropertyName, CBATTErrorDomain, SCStreamErrorDomain, UNErrorDomain;
extern const CFStringRef kCLErrorDomain, LAErrorDomain, kSMDomainUserLaunchd;

int main(void) {
  CFStringRef strings[] = {kMIDIPropertyName, CBATTErrorDomain, SCStreamErrorDomain, UNErrorDomain,
                           kCLErrorDomain, LAErrorDomain, kSMDomainUserLaunchd};
  for (size_t i = 0; i < sizeof strings / sizeof strings[0]; i++) {
    char buf[256];
    if (!strings[i] || !CFStringGetCString(strings[i], buf, sizeof buf, kCFStringEncodingUTF8)) return 1;
    puts(buf);
  }
  return 0;
}
