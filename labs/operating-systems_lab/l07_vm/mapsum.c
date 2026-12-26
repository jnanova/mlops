/* mapsum.c: the energy of every product, read with read and with mmap (given; step 7.5).
 *     ./mapsum ../data/products.bin */
#include "vm.h"
#include "labutil.h"
#include <stdio.h>

int main(int argc, char **argv) {
    const char *path = argc > 1 ? argv[1] : "../data/products.bin";
    long n1, n2;
    double t0 = now_sec();
    double a = 0, b = 0;
    for (int k = 0; k < 100; k++)
        a = sum_energy_read(path, &n1);
    double t1 = now_sec();
    for (int k = 0; k < 100; k++)
        b = sum_energy_mmap(path, &n2);
    double t2 = now_sec();
    printf("read: %ld products with energy, mean %.1f kcal, %.3f ms a pass\n", n1, a / n1, (t1 - t0) * 10);
    printf("mmap: %ld products with energy, mean %.1f kcal, %.3f ms a pass\n", n2, b / n2, (t2 - t1) * 10);
    return 0;
}
