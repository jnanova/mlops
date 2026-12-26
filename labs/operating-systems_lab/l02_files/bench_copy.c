/* bench_copy.c: the time of copying a file with read and write, for buffer sizes from 1 byte to 1 MiB, and with
 * stdio's getc and putc (one byte per call, but buffered).
 *     ./bench_copy SRC OUT.csv          (copies SRC to /tmp; writes one line per method to OUT.csv) */
#include "fileio.h"
#include "labutil.h"
#include <stdio.h>
#include <stdlib.h>
#include <sys/stat.h>
#include <unistd.h>

static double copy_stdio(const char *src, const char *dst) {
    double t = now_sec();
    FILE *in = fopen(src, "r"), *out = fopen(dst, "w");
    if (in == NULL || out == NULL)
        die("bench_copy: fopen");
    int c;
    while ((c = getc(in)) != EOF)
        putc(c, out);
    fclose(in);
    if (fclose(out) != 0)
        die("bench_copy: fclose");
    return now_sec() - t;
}

int main(int argc, char **argv) {
    if (argc != 3) {
        fprintf(stderr, "usage: %s SRC OUT.csv\n", argv[0]);
        return 2;
    }
    char dst[64];
    snprintf(dst, sizeof dst, "/tmp/bench_copy.%d", (int)getpid());
    FILE *csv = fopen(argv[2], "w");
    if (csv == NULL)
        die("bench_copy: %s", argv[2]);
    fprintf(csv, "method,bufsize,seconds,reads,writes\n");
    struct stat st;
    if (stat(argv[1], &st) < 0)
        die("bench_copy: %s", argv[1]);
    double mb = (double)st.st_size / 1e6;
    printf("%-10s %9s %9s %10s %10s %9s\n", "method", "buffer", "seconds", "reads", "writes", "MB/s");
    for (size_t b = 1; b <= (1u << 20); b *= 4) {
        fio_reads = fio_writes = 0;
        double t = now_sec();
        if (copy_file(argv[1], dst, b) < 0)
            die("bench_copy: copy_file");
        t = now_sec() - t;
        printf("%-10s %9zu %9.4f %10ld %10ld %9.1f\n", "read/write", b, t, fio_reads, fio_writes, mb / t);
        fprintf(csv, "read/write,%zu,%.6f,%ld,%ld\n", b, t, fio_reads, fio_writes);
    }
    double t = copy_stdio(argv[1], dst);
    printf("%-10s %9s %9.4f %10s %10s %9.1f\n", "getc/putc", "4096", t, "-", "-", mb / t);
    fprintf(csv, "getc/putc,4096,%.6f,,\n", t);
    fclose(csv);
    unlink(dst);
    return 0;
}
