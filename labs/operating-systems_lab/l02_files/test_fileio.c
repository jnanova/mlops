/* test_fileio.c: the tests of Lab 2 (steps 2.1 to 2.5), in order. */
#include "fileio.h"
#include "labutil.h"
#include <errno.h>
#include <fcntl.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <sys/time.h>
#include <sys/wait.h>
#include <unistd.h>
#include "labtest.h"

static char tmpl[64];

static const char *tmpfile_with(const char *text, size_t n) {
    snprintf(tmpl, sizeof tmpl, "/tmp/test_fileio_XXXXXX");
    int fd = mkstemp(tmpl);
    if (fd < 0 || io_write_all(fd, text, n) < 0)
        die("mkstemp");
    close(fd);
    return tmpl;
}

static char *slurp(const char *path, size_t *len) {   /* the whole file, NUL-terminated */
    int fd = open(path, O_RDONLY);
    if (fd < 0)
        return NULL;
    struct stat st;
    fstat(fd, &st);
    char *b = malloc((size_t)st.st_size + 1);
    *len = (size_t)io_read_full(fd, b, (size_t)st.st_size);
    b[*len] = '\0';
    close(fd);
    return b;
}

static int lowest_free_fd(void) {       /* the descriptor that the next open would get: a leak makes it grow */
    int fd = dup(0);
    close(fd);
    return fd;
}

static uint64_t fnv(const unsigned char *p, size_t n, uint64_t h) {
    for (size_t i = 0; i < n; i++)
        h = (h ^ p[i]) * 1099511628211ULL;
    return h;
}

static void on_alarm(int sig) { (void)sig; }

static void test_write_all(void) {
    SECTION("2.1 write_all");
    int full = open("/dev/full", O_WRONLY);     /* every write to /dev/full fails with ENOSPC */
    errno = 0;
    CHECK_INT(write_all(full, "abc", 3), -1);
    CHECK_INT(errno, ENOSPC);
    close(full);
    /* 8 MiB through a pipe to a slow reader, while a timer interrupts the writer every millisecond: the writes are
       cut short, and only a correct loop delivers every byte, in order */
    size_t n = 8u << 20;
    unsigned char *buf = malloc(n);
    for (size_t i = 0; i < n; i++)
        buf[i] = (unsigned char)(i * 7 + i / 4096);
    int data[2], back[2];
    if (pipe(data) < 0 || pipe(back) < 0)
        die("pipe");
    pid_t pid = fork();
    if (pid == 0) {
        close(data[1]);
        unsigned char b[4096];
        uint64_t h = 1469598103934665603ULL, total = 0;
        ssize_t r;
        while ((r = read(data[0], b, sizeof b)) > 0) {
            h = fnv(b, (size_t)r, h);
            total += (uint64_t)r;
            if ((total & 0xffff) == 0)
                usleep(200);
        }
        uint64_t res[2] = {h, total};
        io_write_all(back[1], res, sizeof res);
        _exit(0);
    }
    close(data[0]);
    struct sigaction sa;
    memset(&sa, 0, sizeof sa);
    sa.sa_handler = on_alarm;           /* no SA_RESTART: a write that has started returns early */
    sigaction(SIGALRM, &sa, NULL);
    struct itimerval it = {{0, 1000}, {0, 1000}}, off = {{0, 0}, {0, 0}};
    setitimer(ITIMER_REAL, &it, NULL);
    fio_writes = 0;
    ssize_t w = write_all(data[1], buf, n);
    setitimer(ITIMER_REAL, &off, NULL);
    close(data[1]);
    uint64_t res[2] = {0, 0};
    io_read_full(back[0], res, sizeof res);
    waitpid(pid, NULL, 0);
    CHECK_INT(w, (long long)n);
    CHECK_INT(res[1], n);
    CHECK(res[0] == fnv(buf, n, 1469598103934665603ULL));
    CHECK(fio_writes > 1);              /* the timer did cut some writes short */
    printf("  write_all: 8 MiB in %ld write calls, with a timer interrupting\n", fio_writes);
    free(buf);
    close(back[0]);
    close(back[1]);
}

static void test_copy_fd(void) {
    SECTION("2.2 copy_fd");
    size_t n = 100000;
    char *text = malloc(n);
    for (size_t i = 0; i < n; i++)
        text[i] = (char)('a' + i % 26);
    const char *src = tmpfile_with(text, n);
    int in = open(src, O_RDONLY);
    char dst[] = "/tmp/test_fileio_out_XXXXXX";
    int out = mkstemp(dst);
    fio_reads = fio_writes = 0;
    CHECK_INT(copy_fd(in, out, 7), 0);
    CHECK_INT(fio_reads, (100000 + 6) / 7 + 1);     /* every full buffer, the last part, and the read that gives 0 */
    close(in);
    close(out);
    size_t len;
    char *got = slurp(dst, &len);
    CHECK_INT(len, n);
    CHECK(got != NULL && memcmp(got, text, n) == 0);
    free(got);
    int wronly = open(dst, O_WRONLY);
    errno = 0;
    CHECK_INT(copy_fd(wronly, STDOUT_FILENO, 64), -1);  /* reading a descriptor opened only for writing */
    CHECK_INT(errno, EBADF);
    close(wronly);
    unlink(src);
    unlink(dst);
    free(text);
}

static void test_copy_file(void) {
    SECTION("2.3 copy_file");
    const char *table = "../data/products.csv";
    char dst[] = "/tmp/test_fileio_copy_XXXXXX";
    close(mkstemp(dst));
    int before = lowest_free_fd();
    CHECK_INT(copy_file(table, dst, 65536), 0);
    size_t a, b;
    char *x = slurp(table, &a), *y = slurp(dst, &b);
    CHECK_INT(b, a);
    CHECK(x != NULL && y != NULL && a == b && memcmp(x, y, a) == 0);
    free(x);
    free(y);
    errno = 0;
    CHECK_INT(copy_file("/tmp/no/such/file", dst, 4096), -1);
    CHECK_INT(errno, ENOENT);
    errno = 0;
    CHECK_INT(copy_file(table, "/tmp/no/such/folder/copy", 4096), -1);
    CHECK_INT(errno, ENOENT);
    errno = 0;
    CHECK_INT(copy_file(dst, dst, 4096), -1);           /* the same file: refused before anything is lost */
    CHECK_INT(errno, EINVAL);
    struct stat st;
    stat(dst, &st);
    CHECK_INT(st.st_size, (long long)a);
    CHECK_INT(lowest_free_fd(), before);               /* no descriptor was left open */
    unlink(dst);
}

static char *tail_of(const char *text, int n) {
    const char *path = tmpfile_with(text, strlen(text));
    char out[] = "/tmp/test_fileio_tail_XXXXXX";
    int o = mkstemp(out), fd = open(path, O_RDONLY);
    int rc = tail_lines(fd, n, o);
    close(fd);
    close(o);
    size_t len;
    char *got = rc == 0 ? slurp(out, &len) : NULL;
    unlink(path);
    unlink(out);
    return got;
}

static void test_tail(void) {
    SECTION("2.4 tail_lines");
    char *s;
    CHECK_STR(s = tail_of("a\nb\nc\n", 2), "b\nc\n"); free(s);
    CHECK_STR(s = tail_of("a\nb\nc\n", 1), "c\n"); free(s);
    CHECK_STR(s = tail_of("a\nb\nc\n", 5), "a\nb\nc\n"); free(s);
    CHECK_STR(s = tail_of("a\nb\nc", 1), "c"); free(s);         /* no newline at the end */
    CHECK_STR(s = tail_of("\n\n", 1), "\n"); free(s);
    size_t L = 5000;                    /* lines longer than the block of 4096 bytes */
    char *big = malloc(3 * (L + 1) + 1), *want = big + (L + 1);
    for (int k = 0; k < 3; k++) {
        memset(big + k * (L + 1), 'x' + k, L);
        big[k * (L + 1) + L] = '\n';
    }
    big[3 * (L + 1)] = '\0';
    s = tail_of(big, 2);
    CHECK(s != NULL && strcmp(s, want) == 0);
    free(s);
    free(big);
}

static void test_append(void) {
    SECTION("2.5 append_line");
    char path[] = "/tmp/test_fileio_log_XXXXXX";
    close(mkstemp(path));
    for (int k = 0; k < 4; k++) {       /* four processes append to one file at the same time */
        if (fork() == 0) {
            char line[64];
            for (int i = 0; i < 500; i++) {
                snprintf(line, sizeof line, "child %d line %03d .........................", k, i);
                if (append_line(path, line) < 0)
                    _exit(1);
            }
            _exit(0);
        }
    }
    int ok = 1, st;
    while (wait(&st) > 0)
        ok &= WIFEXITED(st) && WEXITSTATUS(st) == 0;
    CHECK(ok);
    FILE *f = fopen(path, "r");
    char line[128];
    int count[4] = {0}, good = 0, total = 0;
    while (fgets(line, sizeof line, f)) {
        int k, i;
        total++;
        char want[64];
        if (sscanf(line, "child %d line %d", &k, &i) == 2 && k >= 0 && k < 4 && i == count[k]) {
            snprintf(want, sizeof want, "child %d line %03d .........................\n", k, i);
            if (strcmp(line, want) == 0) {
                count[k]++;
                good++;
            }
        }
    }
    fclose(f);
    CHECK_INT(total, 2000);
    CHECK_INT(good, 2000);              /* every line whole, and each child's lines in its own order */
    unlink(path);
}

int main(void) {
    test_write_all();
    test_copy_fd();
    test_copy_file();
    test_tail();
    test_append();
    return report("test_fileio");
}
