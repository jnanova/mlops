/* records.c: binary records, directories and atomic saves (see records.h). */
#include "records.h"
#include "csv.h"
#include "labutil.h"
#include <dirent.h>
#include <errno.h>
#include <fcntl.h>
#include <libgen.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>

float num_or_nan(const char *s) {
    char *end;
    float x = strtof(s, &end);
    return end == s ? NAN : x;
}

int parse_product(char **f, int nf, struct product *p) {
    /* TODO 3.1: Fill the record from the fields: NAN, 0, '-' or -1 for what is not given; the code padded with NULs */
    (void)f; (void)nf; (void)p;
    TODO("3.1");
}

long convert(const char *csv, const char *bin, const char *names) {
    FILE *in = fopen(csv, "r"), *ob = fopen(bin, "wb"), *on = fopen(names, "wb");
    if (in == NULL || ob == NULL || on == NULL)
        die("convert: cannot open the files");
    char *line = NULL, *f[NCOLS + 1];
    size_t cap = 0;
    long n = 0, lineno = 0;
    uint32_t off = 0;
    /* TODO 3.2: For each line after the header: split, parse, write the name to names and the record to bin */
    (void)off; (void)f; (void)cap; (void)lineno;
    TODO("3.2");
    free(line);
    fclose(in);
    if (fclose(ob) != 0 || fclose(on) != 0)     /* fclose writes what is left in the buffers */
        return -1;
    return n;
}

int read_record(int fd, long i, struct product *p) {
    /* TODO 3.3: Read record i with one pread at offset i times the record size; a short read means no such record */
    (void)fd; (void)i; (void)p;
    TODO("3.3");
}

long dir_size(const char *path, long *nfiles) {
    /* TODO 3.5: Walk the directory with opendir and readdir; lstat each entry; go into folders, add regular files */
    (void)path; (void)nfiles;
    TODO("3.5");
}

int save_atomic(const char *path, const void *buf, size_t n) {
    char tmp[4096];
    snprintf(tmp, sizeof tmp, "%s.tmp", path);
    /* TODO 3.6: Write path.tmp, fsync and close it, rename it over path; on any error remove path.tmp, keep errno */
    (void)buf; (void)n;
    TODO("3.6");
    char dir[4096];
    snprintf(dir, sizeof dir, "%s", path);
    int dfd = open(dirname(dir), O_RDONLY | O_DIRECTORY);
    if (dfd >= 0) {                     /* the new name itself is made durable by an fsync of the directory */
        fsync(dfd);
        close(dfd);
    }
    return 0;
}
