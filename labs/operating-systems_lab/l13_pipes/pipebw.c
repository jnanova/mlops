/* pipebw.c: how fast data goes through a pipe, by the size of each write (given). Writes out/pipebw.csv.
 * A child writes 64 MiB in chunks of 1 byte to 1 MiB; the parent reads it all in 64 KiB reads. */
#include "labutil.h"
#include <stdio.h>
#include <stdlib.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <unistd.h>

int main(void) {
    mkdir("out", 0755);
    FILE *f = fopen("out/pipebw.csv", "w");
    if (f == NULL)
        die("pipebw: out/pipebw.csv");
    fprintf(f, "chunk,mb_per_s\n");
    printf("%10s %12s\n", "chunk", "MB/s");
    static char buf[1 << 20];
    for (size_t chunk = 1; chunk <= (1 << 20); chunk *= 4) {
        size_t total = chunk < 64 ? (size_t)4 << 20 : (size_t)64 << 20;   /* less for tiny chunks: they are slow */
        int p[2];
        if (pipe(p) < 0)
            die("pipe");
        double t0 = now_sec();
        pid_t pid = fork();
        if (pid == 0) {
            close(p[0]);
            for (size_t done = 0; done < total; done += chunk)
                if (io_write_all(p[1], buf, chunk) < 0)
                    _exit(1);
            _exit(0);
        }
        close(p[1]);
        size_t got = 0;
        ssize_t r;
        while ((r = read(p[0], buf, 65536)) > 0)
            got += (size_t)r;
        close(p[0]);
        waitpid(pid, NULL, 0);
        double mbs = (double)got / (now_sec() - t0) / 1e6;
        printf("%10zu %12.1f\n", chunk, mbs);
        fprintf(f, "%zu,%.3f\n", chunk, mbs);
    }
    fclose(f);
    return 0;
}
