/* bbbench.c: the experiments of Lab 11 (given). Writes out/capacity.csv and out/workers.csv.
 *   1. One producer and one consumer pass 200000 items through buffers of capacity 1 to 4096.
 *   2. parse_parallel on the table with 1 to 8 workers, the lines one at a time and in batches of 256. */
#include "bbuf.h"
#include "labutil.h"
#include <stdint.h>
#include <stdio.h>
#include <sys/stat.h>

#define N 200000

static void *produce(void *arg) {
    struct bbuf *b = arg;
    for (long i = 1; i <= N; i++)
        bb_put(b, (void *)(intptr_t)i);
    bb_close(b);
    return NULL;
}

int main(void) {
    mkdir("out", 0755);
    FILE *f = fopen("out/capacity.csv", "w"), *g = fopen("out/workers.csv", "w");
    if (f == NULL || g == NULL)
        die("bbbench: out/");
    fprintf(f, "capacity,seconds,waits_full,waits_empty\n");
    printf("200000 items, one producer, one consumer:\n%9s %9s %12s %12s\n", "capacity", "ms", "waits full",
           "waits empty");
    for (int cap = 1; cap <= 4096; cap *= 4) {
        struct bbuf b;
        bb_init(&b, cap);
        pthread_t t;
        double t0 = now_sec();
        if (pthread_create(&t, NULL, produce, &b) != 0)
            die("bbbench: pthread_create");
        while (bb_get(&b) != NULL)
            ;
        pthread_join(t, NULL);
        double s = now_sec() - t0;
        printf("%9d %9.1f %12ld %12ld\n", cap, s * 1e3, b.waits_full, b.waits_empty);
        fprintf(f, "%d,%.5f,%ld,%ld\n", cap, s, b.waits_full, b.waits_empty);
        bb_destroy(&b);
    }
    fprintf(g, "workers,batch,seconds\n");
    printf("\nparse_parallel on the table (10600 lines), capacity 16:\n");
    struct grade_stats st;
    double t0 = now_sec();
    parse_serial("../data/products.csv", &st);
    double serial = now_sec() - t0;
    printf("  serial, no threads   %6.1f ms\n", serial * 1e3);
    fprintf(g, "0,0,%.5f\n", serial);           /* workers 0: the serial pass */
    printf("  %7s %16s %16s\n", "workers", "1 line an item", "256 lines an item");
    for (int w = 1; w <= 8; w++) {
        double s[2];
        for (int k = 0; k < 2; k++) {
            double best = 1e9;
            for (int rep = 0; rep < 3; rep++) {
                t0 = now_sec();
                parse_parallel("../data/products.csv", w, 16, k == 0 ? 1 : 256, &st);
                double t = now_sec() - t0;
                best = t < best ? t : best;
            }
            s[k] = best;
            fprintf(g, "%d,%d,%.5f\n", w, k == 0 ? 1 : 256, best);
        }
        printf("  %7d %13.1f ms %13.1f ms\n", w, s[0] * 1e3, s[1] * 1e3);
    }
    printf("\nby grade: ");
    for (int k = 0; k < 6; k++)
        printf("%c %ld (%.1f g sugars)  ", k < 5 ? 'a' + k : '-', st.n[k],
               st.with_sugars[k] ? st.sugars[k] / st.with_sugars[k] : 0);
    printf("\n");
    fclose(f);
    fclose(g);
    return 0;
}
