/* iOS, tvOS, watchOS and xrOS SDKs (tests/platform-check.sh): libSystem.B.tbd lists the mach_vm_* functions that
   Libsyscall builds (that libSystem exports them is chosen: docs/SOURCES.md), but <mach/mach_vm.h> is the #error
   of xnu, so the program declares them itself.  With -DINCLUDE_MACH_VM_H: the header, which must not compile. */
#include <mach/mach.h>
#if defined(INCLUDE_MACH_VM_H)
#include <mach/mach_vm.h>
#else
extern kern_return_t mach_vm_allocate(vm_map_t, mach_vm_address_t *, mach_vm_size_t, int);
extern kern_return_t mach_vm_deallocate(vm_map_t, mach_vm_address_t, mach_vm_size_t);
extern kern_return_t mach_vm_region_recurse(vm_map_t, mach_vm_address_t *, mach_vm_size_t *, natural_t *,
                                            vm_region_recurse_info_t, mach_msg_type_number_t *);
#endif

int main(void) {
  mach_vm_address_t addr = 0, found;
  mach_vm_size_t size;
  natural_t depth = 0;
  vm_region_submap_info_data_64_t info;
  mach_msg_type_number_t count = VM_REGION_SUBMAP_INFO_COUNT_64;
  if (mach_vm_allocate(mach_task_self(), &addr, 4096, VM_FLAGS_ANYWHERE) != KERN_SUCCESS) return 1;
  found = addr;
  if (mach_vm_region_recurse(mach_task_self(), &found, &size, &depth, (vm_region_recurse_info_t)&info,
                             &count) != KERN_SUCCESS)
    return 2;
  return mach_vm_deallocate(mach_task_self(), addr, 4096) != KERN_SUCCESS;
}
