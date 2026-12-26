/* pipes.h: pipes (Lab 13).
 *
 *   pipeline2(a, b, &status)     runs a | b: the output of program a is the input of program b; waits for
 *                                both; status is b's wait status. 0, or -1 if a pipe or fork failed  (step 13.1)
 *   pipeline_n(cmds, n)          runs cmds[0] | cmds[1] | ... | cmds[n-1]; the last one's wait status (13.2)
 *   count_by_grade_parallel(csv, k, counts)   k child processes each count the grades of a part of the
 *                                table and send the counts back to the parent through a pipe          (13.3)
 *   send_msg(fd, buf, len)       writes one message: a 4-byte length (big-endian), then the bytes     (13.4)
 *   recv_msg(fd, buf, cap)       reads one message: its length, 0 at the end of the stream, -1 on error;
 *                                after an error the stream is out of step, and should be closed      (13.5)
 *   stream_until_closed(fd, n)   sends up to n messages, and stops cleanly if the reader goes away    (13.6)
 */
#ifndef PIPES_H
#define PIPES_H
#include <stddef.h>
#include <sys/types.h>

int pipeline2(char *const a[], char *const b[], int *status);
int pipeline_n(char *const *const cmds[], int n);
int count_by_grade_serial(const char *csv, long counts[6]);
int count_by_grade_parallel(const char *csv, int k, long counts[6]);
int send_msg(int fd, const void *buf, size_t len);
ssize_t recv_msg(int fd, void *buf, size_t cap);
long stream_until_closed(int fd, long n);
#endif
