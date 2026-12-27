/* atomic.c: four processes write records into one pipe at once; are the records ever mixed? */
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

static long trial(size_t size, int each) {      /* returns the number of records that arrived mixed */
    int p[2];
    if (pipe(p) < 0)
        return -1;
    for (int w = 0; w < 4; w++)
        if (fork() == 0) {
            close(p[0]);
            char *rec = malloc(size);
            memset(rec, 'A' + w, size); /* writer w's records are all one letter */
            for (int i = 0; i < each; i++)
                if (write(p[1], rec, size) != (ssize_t)size)
                    _exit(1);
            _exit(0);
        }
    close(p[1]);
    char *rec = malloc(size);
    long mixed = 0, total = 0;
    size_t got = 0;
    ssize_t n;
    while ((n = read(p[0], rec + got, size - got)) > 0)
        if ((got += (size_t)n) == size) {   /* a whole record: is it all one letter? */
            total++;
            for (size_t i = 1; i < size; i++)
                if (rec[i] != rec[0]) {
                    mixed++;
                    break;
                }
            got = 0;
        }
    close(p[0]);
    while (wait(NULL) > 0)
        ;
    free(rec);
    printf("records of %6zu bytes: %5ld read, %5ld mixed\n", size, total, mixed);
    return mixed;
}

int main(void) {
    printf("PIPE_BUF = %d bytes\n", PIPE_BUF);
    trial(100, 5000);
    trial(PIPE_BUF, 2000);
    trial(PIPE_BUF + 1, 2000);
    trial(100000, 200);
    return 0;
}
