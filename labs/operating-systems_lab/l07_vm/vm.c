/* vm.c: the address space (see vm.h). */
#include "vm.h"
#include "labutil.h"
#include "product.h"
#include <errno.h>
#include <fcntl.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/resource.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <unistd.h>

int parse_maps_line(const char *line, struct region *r) {
    /* TODO 7.1: sscanf the start-end, the permissions and the offset; skip device and inode; the rest is the path */
    (void)line; (void)r;
    TODO("7.1");
}

int region_of(const void *addr, struct region *r) {
    /* TODO 7.2: Read /proc/self/maps line by line; return 1 at the region with start <= addr < end */
    (void)addr; (void)r;
    TODO("7.2");
}

long minor_faults(void) {
    struct rusage u;
    getrusage(RUSAGE_SELF, &u);
    return u.ru_minflt;                 /* page faults served without reading the disk */
}

long faults_for_touch(size_t bytes, size_t stride) {
    /* TODO 7.3: mmap fresh anonymous memory; count minor faults around a loop writing 1 byte every stride; munmap */
    (void)bytes; (void)stride;
    TODO("7.3");
}

long cow_faults(size_t bytes, int write, int *seen) {
    char *p = mmap(NULL, bytes, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    int fd[2];
    if (p == MAP_FAILED || pipe(fd) < 0)
        return -1;
    madvise(p, bytes, MADV_NOHUGEPAGE);
    memset(p, 0, bytes);                /* the parent touches every page: all of them now have frames */
    long faults = -1;
    fflush(stdout);
    /* TODO 7.4: Fork; the child counts its faults over every page and writes the count to the pipe; the parent reads */
    (void)write; (void)seen;
    TODO("7.4");
    close(fd[0]);
    munmap(p, bytes);
    return faults;
}

double sum_energy_read(const char *path, long *n) {
    int fd = open(path, O_RDONLY);
    if (fd < 0)
        return NAN;
    struct product buf[256];
    double sum = 0;
    ssize_t got;
    *n = 0;
    while ((got = io_read_full(fd, buf, sizeof buf)) > 0)
        for (size_t i = 0; i < (size_t)got / sizeof buf[0]; i++)
            if (!isnan(buf[i].nutr[N_ENERGY])) {
                sum += buf[i].nutr[N_ENERGY];
                (*n)++;
            }
    close(fd);
    return sum;
}

double sum_energy_mmap(const char *path, long *n) {
    /* TODO 7.5: open, fstat for the size, mmap it read-only and shared; sum as sum_energy_read does; munmap, close */
    (void)path; (void)n;
    TODO("7.5");
}

int change_mapped(const char *path, int shared) {
    /* TODO 7.6: open read-write; mmap the first page with MAP_SHARED or MAP_PRIVATE; write 'X'; msync if shared */
    (void)path; (void)shared;
    TODO("7.6");
}
