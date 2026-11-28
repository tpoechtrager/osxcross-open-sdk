/* SPDX-License-Identifier: 0BSD */
/* The keys of IOKit/IOUserServer.h in use: the user servers of DriverKit in the registry.  In C the header
   needs the xnu of macOS 12 or later (before, IORPC.h, which it includes, is C++ only). */
#include <CoreFoundation/CoreFoundation.h>
#include <IOKit/IOKitLib.h>
#include <IOKit/IOUserServer.h>
#include <stdio.h>
#include <string.h>

int main(void) {
  io_iterator_t it;
  long n = 0;
  io_object_t o;
  if (IOServiceGetMatchingServices(MACH_PORT_NULL, IOServiceMatching(kIOUserServerClassKey), &it) != KERN_SUCCESS) return 1;
  while ((o = IOIteratorNext(it))) { n++; IOObjectRelease(o); }
  IOObjectRelease(it);
  if (strcmp(kIOUserServerNameKey, "IOUserServerName") || strcmp(kIOUserServerTagKey, "IOUserServerTag")) return 3;
  printf("iokit_userserver ok: %ld user servers\n", n);
  return 0;
}
