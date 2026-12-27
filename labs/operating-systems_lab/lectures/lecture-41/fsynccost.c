/* fsynccost.c: the price of durability: appending 200 records of 100 bytes, with and without fsync */
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

int main(void) {
    char rec[100];
    memset(rec, 'x', sizeof rec);
    rec[99] = '\n';
    const char *names[] = {"write only", "write + fdatasync", "write + fsync"};
    for (int how = 0; how < 3; how++) {
        int fd = open("journal.log", O_WRONLY | O_CREAT | O_TRUNC | O_APPEND, 0644);
        double t0 = now();
        for (int i = 0; i < 200; i++) {
            if (write(fd, rec, sizeof rec) != sizeof rec)
                return 1;
            if (how == 1)
                fdatasync(fd);          /* the data (and the size), not every detail of the inode */
            else if (how == 2)
                fsync(fd);              /* the data and all of the inode */
        }
        double t = now() - t0;
        close(fd);
        printf("%-18s %8.1f us a record\n", names[how], t / 200 * 1e6);
    }
    unlink("journal.log");
    return 0;
}
