/* major.c: a 64 MiB file, evicted from memory, then mapped and read one byte per page */
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/resource.h>
#include <time.h>
#include <unistd.h>

static void faults(long *minor, long *major) {
    struct rusage r;
    getrusage(RUSAGE_SELF, &r);
    *minor = r.ru_minflt, *major = r.ru_majflt;
}

static void pass(int fd, size_t n, int random) {
    posix_fadvise(fd, 0, 0, POSIX_FADV_DONTNEED);   /* evict the file's pages from the page cache */
    char *p = mmap(NULL, n, PROT_READ, MAP_SHARED, fd, 0);
    if (random)
        madvise(p, n, MADV_RANDOM);                 /* "no read-ahead: I will jump about" */
    long mi0, ma0, mi1, ma1;
    volatile char sum = 0;
    struct timespec a, b;
    faults(&mi0, &ma0);
    clock_gettime(CLOCK_MONOTONIC, &a);
    for (size_t i = 0; i < n; i += 4096)
        sum += p[i];                                /* one byte of every page */
    clock_gettime(CLOCK_MONOTONIC, &b);
    faults(&mi1, &ma1);
    printf("%-22s %5ld minor, %5ld major faults, %6.1f ms\n", random ? "MADV_RANDOM:" : "default (read-ahead):",
           mi1 - mi0, ma1 - ma0, (b.tv_sec - a.tv_sec) * 1e3 + (b.tv_nsec - a.tv_nsec) / 1e6);
    munmap(p, n);
}

int main(void) {
    size_t n = 64 << 20;
    int fd = open("big.dat", O_RDWR | O_CREAT | O_TRUNC, 0644);
    char *buf = malloc(1 << 20);
    memset(buf, 7, 1 << 20);
    for (int i = 0; i < 64; i++)
        if (write(fd, buf, 1 << 20) != 1 << 20)
            return 1;
    fsync(fd);                                      /* on the disk, so that its pages can be evicted */
    printf("64 MiB = %zu pages\n", n / 4096);
    pass(fd, n, 0);
    pass(fd, n, 1);
    close(fd);
    unlink("big.dat");
    return 0;
}
