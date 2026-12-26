/* fileio.h: files with system calls (Lab 2). Every function returns -1 on an error, with errno set by the call
 * that failed (and left as it was by the clean-up that follows). */
#ifndef FILEIO_H
#define FILEIO_H
#include <stddef.h>
#include <sys/types.h>

extern long fio_reads, fio_writes;      /* the number of read and write system calls made so far */

ssize_t write_all(int fd, const void *buf, size_t n);          /* writes all n bytes; n, or -1 */
int copy_fd(int in, int out, size_t bufsize);                   /* copies in to out until end of file; 0, or -1 */
int copy_file(const char *src, const char *dst, size_t bufsize);   /* 0, or -1 (EINVAL if src and dst are one file) */
int tail_lines(int fd, int n, int out);                         /* the last n lines of fd to out; 0, or -1 */
int append_line(const char *path, const char *line);            /* line and a newline at the end of path; 0, or -1 */
#endif
