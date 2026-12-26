/* ftail.c: the last lines of a file, found with lseek from the end.
 *     ./ftail [-n LINES] FILE           (the default is 10 lines) */
#include "fileio.h"
#include "labutil.h"
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

int main(int argc, char **argv) {
    int n = 10, opt;
    while ((opt = getopt(argc, argv, "n:")) != -1) {
        if (opt != 'n' || (n = atoi(optarg)) <= 0) {
            fprintf(stderr, "usage: %s [-n LINES] FILE\n", argv[0]);
            return 2;
        }
    }
    if (argc - optind != 1) {
        fprintf(stderr, "usage: %s [-n LINES] FILE\n", argv[0]);
        return 2;
    }
    int fd = open(argv[optind], O_RDONLY);
    if (fd < 0)
        die("ftail: %s", argv[optind]);
    if (tail_lines(fd, n, STDOUT_FILENO) < 0)
        die("ftail: %s", argv[optind]);
    close(fd);
    return 0;
}
