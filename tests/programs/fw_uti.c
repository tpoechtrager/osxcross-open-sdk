/* UniformTypeIdentifiers (data/symbols/doc/, macOS 11.0): no headers, a program declares the names itself;
   the constants are objects of the framework */
#include <CoreFoundation/CoreFoundation.h>
#include <stdio.h>

extern const CFStringRef UTTagClassFilenameExtension;
extern const void *const UTTypePNG;

int main(void) {
  char buf[256] = "(null)";
  if (UTTagClassFilenameExtension) CFStringGetCString(UTTagClassFilenameExtension, buf, sizeof buf, kCFStringEncodingUTF8);
  printf("UTTagClassFilenameExtension: %s\n", buf);
  printf("UTTypePNG: %s\n", UTTypePNG ? "yes" : "no");
  return 0;
}
