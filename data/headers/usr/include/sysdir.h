/*
 * SPDX-License-Identifier: 0BSD
 *
 * sysdir.h -- the standard directories of macOS (macOS 10.12 and later).
 *
 * Written for the osxcross open SDK; not taken from any other header.
 * Where every name and value comes from is listed in docs/SOURCES.md of
 * the generator.  In short:
 *   - the functions, the state and SYSDIR_DIRECTORY_LIBRARY,
 *     SYSDIR_DOMAIN_MASK_LOCAL, _SYSTEM and _ALL: calls in Apple's configd
 *     and system_cmds.
 *   - the other names: calls in open source programs.
 *   - the values and the signatures: NSSystemDirectories.h of Apple's
 *     Libc-997.90.3, the interface that sysdir replaced.
 *
 * Only the names with a public source are here.
 */
#ifndef __SYSDIR_H__
#define __SYSDIR_H__

#include <sys/cdefs.h>
#include <os/availability.h>

__BEGIN_DECLS

typedef enum {
	SYSDIR_DIRECTORY_LIBRARY             = 5,
	SYSDIR_DIRECTORY_DOCUMENT            = 9,
	SYSDIR_DIRECTORY_DESKTOP             = 12,
	SYSDIR_DIRECTORY_CACHES              = 13,
	SYSDIR_DIRECTORY_APPLICATION_SUPPORT = 14,
	SYSDIR_DIRECTORY_DOWNLOADS           = 15,
	SYSDIR_DIRECTORY_MOVIES              = 17,
	SYSDIR_DIRECTORY_MUSIC               = 18,
	SYSDIR_DIRECTORY_PICTURES            = 19,
	SYSDIR_DIRECTORY_SHARED_PUBLIC       = 21
} sysdir_search_path_directory_t;

/* Bits that can be combined, also in C++: the type is an integer, not the enum. */
typedef unsigned int sysdir_search_path_domain_mask_t;
enum {
	SYSDIR_DOMAIN_MASK_USER   = 0x0001,
	SYSDIR_DOMAIN_MASK_LOCAL  = 0x0002,
	SYSDIR_DOMAIN_MASK_SYSTEM = 0x0008,
	SYSDIR_DOMAIN_MASK_ALL    = 0xffff
};

typedef unsigned int sysdir_search_path_enumeration_state;

/* Starts a search.  The state that it returns is for the next function. */
API_AVAILABLE(macos(10.12))
extern sysdir_search_path_enumeration_state
sysdir_start_search_path_enumeration(sysdir_search_path_directory_t dir,
		sysdir_search_path_domain_mask_t domainMask);

/*
 * Writes the next path to a buffer of PATH_MAX bytes and returns the new
 * state, or 0 if there is no other path.  A path in the domain of the user
 * starts with "~".
 */
API_AVAILABLE(macos(10.12))
extern sysdir_search_path_enumeration_state
sysdir_get_next_search_path_enumeration(sysdir_search_path_enumeration_state state,
		char *path);

__END_DECLS

#endif /* __SYSDIR_H__ */
