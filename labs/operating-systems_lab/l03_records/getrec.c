/* getrec.c: one record of products.bin, read by its number with pread, and its name from products.names.
 *     ./getrec FILE.bin FILE.names N */
#include "records.h"
#include "labutil.h"
#include <fcntl.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

int main(int argc, char **argv) {
    if (argc != 4) {
        fprintf(stderr, "usage: %s FILE.bin FILE.names N\n", argv[0]);
        return 2;
    }
    int fd = open(argv[1], O_RDONLY), fn = open(argv[2], O_RDONLY);
    if (fd < 0 || fn < 0)
        die("getrec: open");
    long i = atol(argv[3]);
    struct product p;
    int r = read_record(fd, i, &p);
    if (r < 0)
        die("getrec: read");
    if (r == 0) {
        fprintf(stderr, "getrec: there is no record %ld\n", i);
        return 1;
    }
    char name[200] = "";
    if (pread(fn, name, p.name_len < sizeof name - 1 ? p.name_len : sizeof name - 1, p.name_off) < 0)
        die("getrec: read name");
    printf("record %ld at offset %ld: code %s, \"%s\"\n", i, i * (long)sizeof p, p.code, name);
    printf("  NOVA %d, Nutri-Score %c, additives %d, pack %g\n", p.nova_group, p.nutriscore, p.additives_n,
           (double)p.quantity);
    for (int k = 0; k < N_NUTR; k++)
        printf("  %-14s %8.2f\n", NUTR_NAMES[k], (double)p.nutr[k]);
    close(fd);
    close(fn);
    return 0;
}
