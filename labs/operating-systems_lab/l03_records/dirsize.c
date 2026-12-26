/* dirsize.c: the bytes in the regular files under a folder (symbolic links are not followed).
 *     ./dirsize DIR */
#include "records.h"
#include "labutil.h"
#include <stdio.h>

int main(int argc, char **argv) {
    if (argc != 2) {
        fprintf(stderr, "usage: %s DIR\n", argv[0]);
        return 2;
    }
    long files = 0, bytes = dir_size(argv[1], &files);
    if (bytes < 0)
        die("dirsize: %s", argv[1]);
    printf("%s: %ld bytes in %ld files\n", argv[1], bytes, files);
    return 0;
}
