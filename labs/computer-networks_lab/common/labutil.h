/* labutil.h: small helpers that every lab of Computer Networks may use.
 *
 *   TODO("2.1")               a step that is not written yet: prints which, and stops the program with status 3
 *   now_sec()                 a monotonic clock, in seconds (for timing)
 *   die(fmt, ...)             prints the message, and strerror(errno) if errno is set, then exits with status 1
 *   io_write_all(fd, b, n)    writes all n bytes, looping over short writes and EINTR (a socket included)
 *   io_read_full(fd, b, n)    reads n bytes, or fewer only at end of file; -1 on error     (the reading twin)
 *   io_save_atomic(path,b,n)  writes path.tmp, fsyncs it, renames it over path (the atomic save of systems programming)
 */
#ifndef LABUTIL_H
#define LABUTIL_H
#include <stddef.h>
#include <sys/types.h>

_Noreturn void lab_todo(const char *id, const char *file);
#define TODO(id) lab_todo(id, __FILE__)

double now_sec(void);
_Noreturn void die(const char *fmt, ...) __attribute__((format(printf, 1, 2)));
ssize_t io_write_all(int fd, const void *buf, size_t n);
ssize_t io_read_full(int fd, void *buf, size_t n);
int io_save_atomic(const char *path, const void *buf, size_t n);
#endif
