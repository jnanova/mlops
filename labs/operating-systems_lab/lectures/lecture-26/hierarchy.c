/* hierarchy.c: the time of one dependent load, in a random cycle through working sets of 16 KiB to 256 MiB */
#include <stdio.h>
#include <stdlib.h>
#include <sys/mman.h>
#include <time.h>

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

static unsigned long long state = 88172645463325252ULL;
static unsigned long long rnd(void) {   /* xorshift: a fast random-number generator */
    state ^= state << 13, state ^= state >> 7, state ^= state << 17;
    return state;
}

static double chase(size_t bytes) {
    size_t lines = bytes / 64;
    char *a = mmap(NULL, bytes, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    madvise(a, bytes, MADV_HUGEPAGE);   /* huge pages if possible: measure the caches, not the TLB */
    size_t *order = malloc(lines * sizeof *order);
    for (size_t i = 0; i < lines; i++)
        order[i] = i;
    for (size_t i = lines - 1; i > 0; i--) {
        size_t j = rnd() % (i + 1), t = order[i];
        order[i] = order[j], order[j] = t;
    }
    for (size_t i = 0; i < lines; i++)  /* line order[i] holds the address of line order[i + 1] */
        *(char **)(a + order[i] * 64) = a + order[(i + 1) % lines] * 64;
    char *p = a + order[0] * 64;
    for (size_t i = 0; i < lines; i++)
        p = *(char **)p;
    long n = 10000000;
    double t0 = now();
    for (long i = 0; i < n; i++)
        p = *(char **)p;
    double t = now() - t0;
    munmap(a, bytes);
    free(order);
    return p ? t / n * 1e9 : 0;
}

int main(void) {
    for (size_t kib = 16; kib <= 256 * 1024; kib *= 4)
        printf("%7zu KiB: %6.1f ns a load\n", kib, chase(kib * 1024));
    return 0;
}
