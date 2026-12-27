/* mr.c: the mean sugars of the products by Nutri-Score grade, as a map-reduce over K worker processes */
#include "labutil.h"
#include "product.h"
#include <fcntl.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <unistd.h>

struct part {                           /* one worker's result: a message of fixed size */
    long n[6];                          /* products with sugars given, by grade a to e, and with no grade */
    double sugars[6];                   /* their total sugars */
};

static void map(const struct product *p, long lo, long hi, int reps, struct part *out) {
    for (int r = 0; r < reps; r++)      /* reps > 1 stands for a table reps times larger */
        for (long i = lo; i < hi; i++) {
            if (isnan(p[i].nutr[N_SUGARS]))
                continue;               /* a missing value is left out, not counted as 0 */
            char g = p[i].nutriscore;
            int k = g >= 'a' && g <= 'e' ? g - 'a' : 5;
            out->n[k]++;
            out->sugars[k] += p[i].nutr[N_SUGARS];
        }
}

static double run(const struct product *p, long n, int k, int reps, struct part *total) {
    double t0 = now_sec();
    int fd[16];
    fflush(stdout);
    for (int w = 0; w < k; w++) {
        int pf[2];
        if (pipe(pf) < 0)
            die("pipe");
        if (fork() == 0) {              /* the map: worker w takes records w*n/k to (w+1)*n/k */
            close(pf[0]);
            struct part mine = {{0}, {0}};
            map(p, w * n / k, (w + 1) * n / k, reps, &mine);
            _exit(io_write_all(pf[1], &mine, sizeof mine) == sizeof mine ? 0 : 1);
        }
        close(pf[1]);
        fd[w] = pf[0];
    }
    *total = (struct part){{0}, {0}};
    for (int w = 0; w < k; w++) {       /* the reduce: add up the workers' parts */
        struct part theirs;
        if (io_read_full(fd[w], &theirs, sizeof theirs) != sizeof theirs)
            die("worker %d sent no result", w);
        close(fd[w]);
        for (int g = 0; g < 6; g++) {
            total->n[g] += theirs.n[g];
            total->sugars[g] += theirs.sugars[g];
        }
    }
    while (wait(NULL) > 0)
        ;
    return now_sec() - t0;
}

int main(void) {
    int fd = open("../data/products.bin", O_RDONLY);
    struct stat st;
    if (fd < 0 || fstat(fd, &st) < 0)
        die("products.bin");
    const struct product *p = mmap(NULL, (size_t)st.st_size, PROT_READ, MAP_PRIVATE, fd, 0);
    long n = st.st_size / (long)sizeof *p;  /* the mapping is inherited by every worker: nothing is copied */
    struct part r;
    for (int reps = 1; reps <= 1000; reps *= 1000) {
        printf("the table %4d time%s:", reps, reps > 1 ? "s" : " ");
        for (int k = 1; k <= 4; k *= 4) {
            double best = 1e9;          /* the best of 5 runs */
            for (int t = 0; t < 5; t++) {
                double s = run(p, n, k, reps, &r);
                best = s < best ? s : best;
            }
            printf("   %d worker%s %6.2f ms", k, k > 1 ? "s" : " ", best * 1e3);
        }
        printf("\n");
    }
    run(p, n, 4, 1, &r);
    printf("%ld products; mean sugars (g per 100 g) by grade:\n", n);
    for (int g = 0; g < 6; g++)
        printf("  %c  %5ld products  %5.1f g\n", g < 5 ? 'a' + g : '-', r.n[g], r.sugars[g] / r.n[g]);
    return 0;
}
