/* fifo.c: a named pipe joins two processes that are not parent and child */
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

int main(void) {
    const char *path = "jobs.fifo";
    unlink(path);
    if (mkfifo(path, 0600) < 0) {       /* a name in the file system; the data never go to the disk */
        perror("mkfifo");
        return 1;
    }
    struct stat st;
    stat(path, &st);
    printf("%s is a FIFO: %s, size %ld\n", path, S_ISFIFO(st.st_mode) ? "yes" : "no", (long)st.st_size);
    fflush(stdout);
    if (fork() == 0) {                  /* the writer: any process that knows the name */
        sleep(1);
        int fd = open(path, O_WRONLY);
        const char msg[] = "train model-7 epochs=3\n";
        if (write(fd, msg, sizeof msg - 1) < 0)
            _exit(1);
        close(fd);
        _exit(0);
    }
    double t0 = now();
    int fd = open(path, O_RDONLY);      /* waits until some process opens the other end */
    printf("reader: open returned after %.1f s, when the writer opened its end\n", now() - t0);
    char buf[100];
    ssize_t n = read(fd, buf, sizeof buf - 1);
    buf[n > 0 ? n : 0] = '\0';
    printf("reader: got \"%.*s\"\n", (int)strcspn(buf, "\n"), buf);
    printf("reader: next read returns %zd (the writer closed)\n", read(fd, buf, sizeof buf));
    close(fd);
    wait(NULL);
    unlink(path);
    return 0;
}
