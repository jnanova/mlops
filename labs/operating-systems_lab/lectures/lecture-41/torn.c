/* torn.c: a checkpoint is rewritten while its writer is killed at a random moment: in place, and by a rename */
#include <fcntl.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

#define SIZE (4 << 20)                  /* a checkpoint of 4 MiB */
static char buf[SIZE];

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

static void save(const char *path, char version, int by_rename, int ready_fd) {
    memset(buf, version, SIZE);         /* every byte of checkpoint v is the letter v */
    if (ready_fd >= 0 && write(ready_fd, "", 1) != 1)  /* tell the parent: the saving starts now */
        _exit(1);
    char tmp[64];
    snprintf(tmp, sizeof tmp, "%s.tmp", path);
    int fd = open(by_rename ? tmp : path, O_WRONLY | O_CREAT | O_TRUNC, 0644);
    for (int off = 0; off < SIZE; off += 65536)    /* written in pieces, as a real program writes */
        if (write(fd, buf + off, 65536) != 65536)
            _exit(1);
    if (by_rename) {
        fsync(fd);                      /* the new data on the disk first... */
        close(fd);
        rename(tmp, path);              /* ...then the name moves over to them, in one step */
    } else
        close(fd);
}

static char check(const char *path) {   /* 'A' (the old one, whole), 'B' (the new one, whole), or 't' (torn) */
    int fd = open(path, O_RDONLY);
    ssize_t n = read(fd, buf, SIZE);
    close(fd);
    if (n != SIZE)
        return 't';                     /* cut short */
    for (ssize_t i = 1; i < n; i++)
        if (buf[i] != buf[0])
            return 't';                 /* part old, part new */
    return buf[0];
}

/* Starts a child that saves version 'B' of the checkpoint; returns once the child has begun to save. */
static pid_t start_save(int by_rename) {
    int p[2];
    if (pipe(p) < 0)
        return -1;
    pid_t pid = fork();
    if (pid == 0) {
        save("model.ckpt", 'B', by_rename, p[1]);
        _exit(0);
    }
    char c;
    if (read(p[0], &c, 1) != 1)         /* wait until the save has started */
        pid = -1;
    close(p[0]);
    close(p[1]);
    return pid;
}

int main(void) {
    srand(1);
    for (int by_rename = 0; by_rename < 2; by_rename++) {
        save("model.ckpt", 'A', 0, -1); /* the old checkpoint, complete */
        pid_t first = start_save(by_rename);       /* one save with no crash, to see how long a save takes */
        double t0 = now();
        waitpid(first, NULL, 0);
        double took = now() - t0;
        int count[3] = {0, 0, 0};
        for (int trial = 0; trial < 20; trial++) {
            save("model.ckpt", 'A', 0, -1);
            pid_t pid = start_save(by_rename);
            usleep((useconds_t)(rand() % 1000 * took * 1.25e3));   /* the "crash": at a random moment of the save */
            kill(pid, SIGKILL);
            waitpid(pid, NULL, 0);
            char r = check("model.ckpt");
            count[r == 'A' ? 0 : r == 'B' ? 1 : 2]++;
            unlink("model.ckpt.tmp");
        }
        printf("%-16s (a save takes %4.1f ms) 20 crashes: %2d old, %2d new, %2d torn\n",
               by_rename ? "write and rename" : "write in place", took * 1e3, count[0], count[1], count[2]);
    }
    unlink("model.ckpt");
    return 0;
}
