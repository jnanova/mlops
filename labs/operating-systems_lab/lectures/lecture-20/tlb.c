/* tlb.c: a random cycle through N cache lines, packed into N/64 pages or one per page */
#include <stdio.h>
#include <stdlib.h>
#include <sys/mman.h>
#include <time.h>

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

static size_t where(size_t k, size_t gap) {          /* the byte offset of line k */
    return gap == 64 ? k * 64 : k * gap + (k % 64) * 64; /* spread: a different line in each page */
}

static double chase(size_t lines, size_t gap) {
    char *a = mmap(NULL, lines * gap, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    size_t *order = malloc(lines * sizeof *order);
    for (size_t i = 0; i < lines; i++)
        order[i] = i;
    srand(1);
    for (size_t i = lines - 1; i > 0; i--) {         /* a random order: no prefetching can guess it */
        size_t j = (size_t)rand() % (i + 1), t = order[i];
        order[i] = order[j], order[j] = t;
    }
    for (size_t i = 0; i < lines; i++)               /* each line holds the address of the next */
        *(char **)(a + where(order[i], gap)) = a + where(order[(i + 1) % lines], gap);
    char *p = a + where(order[0], gap);
    for (size_t i = 0; i < lines; i++)               /* one round to warm the caches */
        p = *(char **)p;
    long n = 20000000;
    double t0 = now();
    for (long i = 0; i < n; i++)
        p = *(char **)p;
    double t = now() - t0;
    munmap(a, lines * gap);
    free(order);
    return p ? t / n * 1e9 : 0;
}

int main(void) {
    for (size_t lines = 64; lines <= 16384; lines *= 4)
        printf("%5zu lines (%4zu KiB of data): packed in %3zu pages %5.2f ns; one per page %5.2f ns\n", lines,
               lines * 64 / 1024, lines / 64, chase(lines, 64), chase(lines, 4096));
    return 0;
}
