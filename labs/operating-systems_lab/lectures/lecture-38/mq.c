/* mq.c: a POSIX message queue keeps each message whole, and delivers the most urgent first */
#include <fcntl.h>
#include <mqueue.h>
#include <stdio.h>
#include <string.h>

int main(void) {
    struct mq_attr a = {.mq_maxmsg = 10, .mq_msgsize = 64};
    mq_unlink("/course_jobs");
    mqd_t q = mq_open("/course_jobs", O_CREAT | O_RDWR, 0600, &a);
    if (q == (mqd_t)-1) {
        perror("mq_open");
        return 1;
    }
    mq_send(q, "evaluate model-3", 16, 1);
    mq_send(q, "train model-4", 13, 1);
    mq_send(q, "stop now", 8, 9);       /* priority 9: ahead of the others */
    mq_getattr(q, &a);
    printf("%ld messages waiting\n", a.mq_curmsgs);
    char buf[64];
    unsigned prio;
    ssize_t n;
    while (a.mq_curmsgs-- > 0 && (n = mq_receive(q, buf, sizeof buf, &prio)) >= 0)
        printf("received %2zd bytes, priority %u: \"%.*s\"\n", n, prio, (int)n, buf);
    mq_close(q);
    mq_unlink("/course_jobs");
    return 0;
}
