/* jobs.c: a queue. Each job needs some seconds. The computer works on the first job for at most 2 seconds; if the job
 * is not finished then, it goes to the end of the queue.    ./jobs 3 1 5 */
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>

typedef struct Node {
    int job, seconds;
    struct Node *next;
} Node;

typedef struct {
    Node *first, *last;         /* both NULL if the queue is empty */
} Queue;

/* Puts a job at the end of the queue. */
void enqueue(Queue *q, int job, int seconds)
{
    /* TODO 42.3: the new node goes after q->last; what is different if the queue is empty? */
    (void)q; (void)job; (void)seconds;
}

/* Takes the first job off. Returns false if the queue is empty. */
bool dequeue(Queue *q, int *job, int *seconds)
{
    /* TODO 42.4: when the last node goes, q->last must become NULL too */
    (void)q; (void)job; (void)seconds; return false;
}

int main(int argc, char *argv[])
{
    Queue q = {NULL, NULL};
    int clock = 0, job, left;

    for (int i = 1; i < argc; i++) {
        enqueue(&q, i, atoi(argv[i]));
    }
    while (dequeue(&q, &job, &left)) {
        int now = left < 2 ? left : 2;
        clock += now;
        if (left > now) {
            enqueue(&q, job, left - now);
            printf("%2d s: job %d waits again, %d s left\n", clock, job, left - now);
        } else {
            printf("%2d s: job %d is finished\n", clock, job);
        }
    }
    return 0;
}
