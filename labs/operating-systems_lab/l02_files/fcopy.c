/* fcopy.c: copies a file with read and write.
 *     ./fcopy [-b BUFSIZE] SRC DST      (BUFSIZE in bytes; the default is 4096)
 * prints the number of read and write calls it made. */
#include "fileio.h"
#include "labutil.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

int main(int argc, char **argv) {
    size_t bufsize = 4096;
    int opt;
    while ((opt = getopt(argc, argv, "b:")) != -1) {
        if (opt != 'b' || (bufsize = strtoul(optarg, NULL, 10)) == 0) {
            fprintf(stderr, "usage: %s [-b BUFSIZE] SRC DST\n", argv[0]);
            return 2;
        }
    }
    if (argc - optind != 2) {
        fprintf(stderr, "usage: %s [-b BUFSIZE] SRC DST\n", argv[0]);
        return 2;
    }
    if (copy_file(argv[optind], argv[optind + 1], bufsize) < 0)
        die("fcopy: %s to %s", argv[optind], argv[optind + 1]);
    printf("fcopy: %ld reads, %ld writes, buffer %zu bytes\n", fio_reads, fio_writes, bufsize);
    return 0;
}
