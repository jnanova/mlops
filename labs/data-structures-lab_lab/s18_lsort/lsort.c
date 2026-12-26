/* lsort.c: counting sort and LSD radix sort (Session 18). */
#include "bench.h"
#include "lsort.h"

int counting_sort(const Rec *in, Rec *out, size_t n, int k) {
    size_t *cnt = ccalloc((size_t)k, sizeof *cnt);   /* cnt[v]: the records with key v, then with key <= v */
    if (cnt == NULL)
        return -1;
    /* TODO 18.1: Count the records with each key; then add each counter to the one after it, so that cnt[v] is the number of keys <= v */
    (void)in; (void)n;
    /* TODO 18.2: From the last record to the first: lower cnt[key] by one and put the record at out[cnt[key]] */
    (void)in; (void)out; (void)n;
    cfree(cnt);
    return 0;
}

/* One pass of radix sort: src[0..n-1] sorted stably by the byte (x >> shift) & 255 into dst[0..n-1]. */
static void radix_pass(const uint32_t *src, uint32_t *dst, size_t n, int shift) {
    size_t cnt[256] = {0};
    /* TODO 18.3: Counting sort on the byte (x >> shift) & 255: count, running sums, then place from the last key to the first */
    (void)src; (void)dst; (void)n; (void)shift; (void)cnt;
}

int radix_sort(uint32_t *a, size_t n) {
    uint32_t *buf = cmalloc(n * sizeof *buf + 1);   /* + 1: cmalloc(0) may return NULL */
    if (buf == NULL)
        return -1;
    /* TODO 18.4: Four passes, shift 0, 8, 16 and 24, each from src into dst; then swap src and dst. The fourth pass ends in a */
    (void)a; (void)n; (void)radix_pass;
    cfree(buf);
    return 0;
}
