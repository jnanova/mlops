/* loader.c: trains energy = w0 fat + w1 carbohydrates + w2 protein on batches from worker processes (given).
 *     ./loader NWORKERS [LOSS.csv]      10 epochs; the loss of every 10th batch goes to LOSS.csv */
#include "shm.h"
#include "labutil.h"
#include <stdio.h>
#include <stdlib.h>

int main(int argc, char **argv) {
    int nw = argc > 1 ? atoi(argv[1]) : 3;
    static struct model m;
    double t0 = now_sec();
    if (load_and_train("../data/products.bin", nw, 8, 10, &m) < 0)
        die("loader: a worker failed");
    double t = now_sec() - t0;
    printf("%d workers: %ld batches, %ld products in %.1f ms\n", nw, m.batches, m.samples, t * 1e3);
    printf("energy = %.2f fat + %.2f carbohydrates + %.2f protein   (Atwater: 9, 4, 4)\n", m.w[0], m.w[1], m.w[2]);
    if (argc > 2) {
        FILE *f = fopen(argv[2], "w");
        if (f == NULL)
            die("loader: %s", argv[2]);
        fprintf(f, "batch,mse\n");
        for (int i = 0; i < m.nloss; i++)
            fprintf(f, "%d,%.4f\n", i * 10, m.loss[i]);
        fclose(f);
    }
    return 0;
}
