/* csv2bin.c: the products table converted to binary records and a file of names.
 *     ./csv2bin TABLE.csv OUT.bin OUT.names */
#include "records.h"
#include "labutil.h"
#include <stdio.h>
#include <sys/stat.h>

int main(int argc, char **argv) {
    if (argc != 4) {
        fprintf(stderr, "usage: %s TABLE.csv OUT.bin OUT.names\n", argv[0]);
        return 2;
    }
    double t = now_sec();
    long n = convert(argv[1], argv[2], argv[3]);
    if (n < 0)
        die("csv2bin");
    t = now_sec() - t;
    struct stat a, b, c;
    stat(argv[1], &a);
    stat(argv[2], &b);
    stat(argv[3], &c);
    printf("csv2bin: %ld products in %.3f s\n", n, t);
    printf("  %-28s %9lld bytes (%.0f bytes a product)\n", argv[1], (long long)a.st_size, (double)a.st_size / n);
    printf("  %-28s %9lld bytes (%zu bytes a product)\n", argv[2], (long long)b.st_size, sizeof(struct product));
    printf("  %-28s %9lld bytes\n", argv[3], (long long)c.st_size);
    return 0;
}
