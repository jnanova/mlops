/* fileio.c: files with system calls (see fileio.h). */
#include "fileio.h"
#include "labutil.h"
#include <errno.h>
#include <fcntl.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>

long fio_reads = 0, fio_writes = 0;

ssize_t write_all(int fd, const void *buf, size_t n) {
    /* TODO 2.1: Call write until all n bytes are written: move on by what each call wrote; try again after EINTR */
    (void)fd; (void)buf; (void)n;
    TODO("2.1");
}

int copy_fd(int in, int out, size_t bufsize) {
    /* TODO 2.2: Read into a buffer of bufsize bytes and write out what each read gave, until read returns 0 */
    (void)in; (void)out; (void)bufsize;
    TODO("2.2");
}

int copy_file(const char *src, const char *dst, size_t bufsize) {
    /* TODO 2.3: Open src for reading; refuse a dst that is the same file; open dst to write, create or truncate it */
    (void)src; (void)dst; (void)bufsize;
    TODO("2.3");
}

int tail_lines(int fd, int n, int out) {
    /* TODO 2.4: From the end of the file, read blocks backwards with lseek and count newlines until n lines are found */
    (void)fd; (void)n; (void)out;
    TODO("2.4");
}

int append_line(const char *path, const char *line) {
    /* TODO 2.5: Open with O_APPEND and write the line and its newline in one call, so that writers never mix */
    (void)path; (void)line;
    TODO("2.5");
}
