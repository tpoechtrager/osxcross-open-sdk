/* SPDX-License-Identifier: 0BSD */
/* sysdir.h: the paths of each directory and domain.  The expected paths are those of
   gen/NSSystemDirectories.c in Apple's Libc-997.90.3.  Built as C and as C++. */
#include <limits.h>
#include <stdio.h>
#include <string.h>
#include <sysdir.h>

static int check(sysdir_search_path_directory_t dir, sysdir_search_path_domain_mask_t domain, const char *expected) {
  char path[PATH_MAX] = "";
  sysdir_search_path_enumeration_state state = sysdir_start_search_path_enumeration(dir, domain);
  state = sysdir_get_next_search_path_enumeration(state, path);
  if (state != 0 && strcmp(path, expected) == 0) return 0;
  printf("directory %d, domain %d: \"%s\" instead of \"%s\"\n", (int)dir, (int)domain, path, expected);
  return 1;
}

int main(void) {
  char path[PATH_MAX];
  int bad = 0, user = 0, local = 0, system = 0;
  sysdir_search_path_enumeration_state state;
  bad += check(SYSDIR_DIRECTORY_LIBRARY, SYSDIR_DOMAIN_MASK_USER, "~/Library");
  bad += check(SYSDIR_DIRECTORY_LIBRARY, SYSDIR_DOMAIN_MASK_LOCAL, "/Library");
  bad += check(SYSDIR_DIRECTORY_LIBRARY, SYSDIR_DOMAIN_MASK_SYSTEM, "/System/Library");
  bad += check(SYSDIR_DIRECTORY_DOCUMENT, SYSDIR_DOMAIN_MASK_USER, "~/Documents");
  bad += check(SYSDIR_DIRECTORY_DESKTOP, SYSDIR_DOMAIN_MASK_USER, "~/Desktop");
  bad += check(SYSDIR_DIRECTORY_CACHES, SYSDIR_DOMAIN_MASK_USER, "~/Library/Caches");
  bad += check(SYSDIR_DIRECTORY_APPLICATION_SUPPORT, SYSDIR_DOMAIN_MASK_USER, "~/Library/Application Support");
  bad += check(SYSDIR_DIRECTORY_DOWNLOADS, SYSDIR_DOMAIN_MASK_USER, "~/Downloads");
  bad += check(SYSDIR_DIRECTORY_MOVIES, SYSDIR_DOMAIN_MASK_USER, "~/Movies");
  bad += check(SYSDIR_DIRECTORY_MUSIC, SYSDIR_DOMAIN_MASK_USER, "~/Music");
  bad += check(SYSDIR_DIRECTORY_PICTURES, SYSDIR_DOMAIN_MASK_USER, "~/Pictures");
  bad += check(SYSDIR_DIRECTORY_SHARED_PUBLIC, SYSDIR_DOMAIN_MASK_USER, "~/Public");
  state = sysdir_start_search_path_enumeration(SYSDIR_DIRECTORY_LIBRARY, SYSDIR_DOMAIN_MASK_ALL);
  while ((state = sysdir_get_next_search_path_enumeration(state, path)) != 0) {
    user |= !strcmp(path, "~/Library");
    local |= !strcmp(path, "/Library");
    system |= !strcmp(path, "/System/Library");
  }
  if (!user || !local || !system) {
    puts("not every domain in SYSDIR_DOMAIN_MASK_ALL");
    bad++;
  }
  user = local = system = 0;
  state = sysdir_start_search_path_enumeration(SYSDIR_DIRECTORY_LIBRARY, SYSDIR_DOMAIN_MASK_LOCAL | SYSDIR_DOMAIN_MASK_SYSTEM);
  while ((state = sysdir_get_next_search_path_enumeration(state, path)) != 0) {
    user |= !strcmp(path, "~/Library");
    local |= !strcmp(path, "/Library");
    system |= !strcmp(path, "/System/Library");
  }
  if (user || !local || !system) {
    puts("wrong domains for local and system");
    bad++;
  }
  if (!bad) puts("sysdir ok");
  return bad != 0;
}
