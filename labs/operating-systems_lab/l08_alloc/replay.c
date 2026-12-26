/* replay.c: runs a trace of allocation calls (given).
 *     ./replay first|best|libc TRACE [HEAP.csv [SUMMARY.csv]]
 * A trace has one call a line:  a ID SIZE (malloc)   f ID (free)   r ID SIZE (realloc), after a first line
 * "# NAME". Every block gets its ID in its first and last byte, and these are checked when it is freed or moved,
 * so a block that overlaps another is caught. Prints the calls, the failures, the peak of the live payload, the
 * peak extent of the heap (how far into the arena the blocks reach), the utilisation (the first over the second)
 * and the time. With our allocator, HEAP.csv gets the blocks at the end (for the heap map); SUMMARY.csv gets
 * the printed line as a row of CSV (appended). */
#include "alloc.h"
#include "labutil.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct op {
    char kind;
    int id;
    size_t size;
};

int main(int argc, char **argv) {
    if (argc < 3)
        die("usage: replay first|best|libc TRACE [HEAP.csv [SUMMARY.csv]]");
    const char *policy = argv[1];
    int libc = strcmp(policy, "libc") == 0;
    a_policy = strcmp(policy, "best") == 0 ? BEST_FIT : FIRST_FIT;
    FILE *f = fopen(argv[2], "r");
    if (f == NULL)
        die("replay: %s", argv[2]);
    char name[64] = "trace", line[100];
    size_t nops = 0, cap = 1024;
    struct op *ops = malloc(cap * sizeof *ops);
    int max_id = 0;
    while (fgets(line, sizeof line, f)) {
        struct op o = {0};
        if (line[0] == '#') {
            sscanf(line, "# %63s", name);
            continue;
        }
        if (sscanf(line, " %c %d %zu", &o.kind, &o.id, &o.size) < 2)
            continue;
        if (nops == cap)
            ops = realloc(ops, (cap *= 2) * sizeof *ops);
        ops[nops++] = o;
        if (o.id > max_id)
            max_id = o.id;
    }
    fclose(f);
    char **ptr = calloc((size_t)max_id + 1, sizeof *ptr);
    size_t *len = calloc((size_t)max_id + 1, sizeof *len);
    if (!libc && a_init(64 << 20) < 0)
        die("replay: a_init");
    long failed = 0, broken = 0;
    size_t live = 0, peak_live = 0, peak_extent = 0;
    double t0 = now_sec();
    for (size_t i = 0; i < nops; i++) {
        struct op o = ops[i];
        char *p = ptr[o.id];
        if (p != NULL && (p[0] != (char)o.id || p[len[o.id] - 1] != (char)o.id))
            broken++;                   /* someone wrote over this block */
        if (o.kind == 'f') {
            libc ? free(p) : a_free(p);
            live -= len[o.id];
            ptr[o.id] = NULL;
            len[o.id] = 0;
            continue;
        }
        char *q = o.kind == 'a' ? (libc ? malloc(o.size) : a_malloc(o.size))
                                : (libc ? realloc(p, o.size) : a_realloc(p, o.size));
        if (q == NULL) {
            failed++;
            continue;
        }
        live += o.size - len[o.id];
        ptr[o.id] = q;
        len[o.id] = o.size;
        q[0] = q[o.size - 1] = (char)o.id;
        if (live > peak_live)
            peak_live = live;
        if (!libc && (size_t)(q + o.size - a_base()) > peak_extent)
            peak_extent = (size_t)(q + o.size - a_base());
    }
    double ms = (now_sec() - t0) * 1e3;
    if (libc)
        printf("%-7s %-5s %7zu calls, %ld failed, %ld broken, peak live %8zu B, %.2f ms\n", name, policy, nops,
               failed, broken, peak_live, ms);
    else
        printf("%-7s %-5s %7zu calls, %ld failed, %ld broken, peak live %8zu B, peak extent %8zu B, "
               "utilisation %5.1f%%, %.2f ms, heap check: %d problems\n", name, policy, nops, failed, broken,
               peak_live, peak_extent, 100.0 * (double)peak_live / (double)peak_extent, ms, a_check(1));
    if (!libc && argc > 3) {
        FILE *h = fopen(argv[3], "w");
        if (h == NULL)
            die("replay: %s", argv[3]);
        a_dump(h);
        fclose(h);
    }
    if (argc > 4) {
        FILE *s = fopen(argv[4], "a");
        if (s == NULL)
            die("replay: %s", argv[4]);
        fprintf(s, "%s,%s,%zu,%ld,%zu,%zu,%.3f\n", name, policy, nops, failed, peak_live, libc ? 0 : peak_extent, ms);
        fclose(s);
    }
    for (int i = 0; i <= max_id; i++)   /* the blocks still live at the end: libc's are given back */
        if (libc)
            free(ptr[i]);
    free(ptr);
    free(len);
    free(ops);
    return broken != 0;
}
