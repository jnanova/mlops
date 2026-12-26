/* vm.h: the address space (Lab 7).
 *
 *   parse_maps_line(line, r)        one line of /proc/self/maps into a struct region: 0, or -1      (step 7.1)
 *   region_of(addr, r)              the region of this process that holds addr: 1, or 0 if none     (step 7.2)
 *   faults_for_touch(bytes, stride) maps bytes of fresh memory, writes one byte every stride bytes,
 *                                   and returns the minor page faults that this caused              (step 7.3)
 *   cow_faults(bytes, write, &seen) after fork, the faults of a child that reads or writes every page
 *                                   of memory the parent had filled; seen is the parent's first byte afterwards (7.4)
 *   sum_energy_mmap(path, &n)       the sum of the energy of the records of products.bin, read through mmap (7.5)
 *   change_mapped(path, shared)     maps the file, writes 'X' into its first byte, unmaps: does the file change? (7.6)
 *   sum_energy_read(path, &n)       the same sum as 7.5 with read, for comparison (given)
 */
#ifndef VM_H
#define VM_H
#include <stddef.h>

struct region {
    unsigned long start, end;   /* [start, end): the addresses of the region */
    char perms[5];              /* "r-xp": read, write, execute, and p (private) or s (shared) */
    unsigned long offset;       /* where in the file the region starts (0 for memory with no file) */
    char path[256];             /* the file, "[heap]", "[stack]" and so on; "" for anonymous memory */
};

int parse_maps_line(const char *line, struct region *r);
int region_of(const void *addr, struct region *r);
long minor_faults(void);
long faults_for_touch(size_t bytes, size_t stride);
long cow_faults(size_t bytes, int write, int *seen);
double sum_energy_mmap(const char *path, long *n);
double sum_energy_read(const char *path, long *n);
int change_mapped(const char *path, int shared);
#endif
