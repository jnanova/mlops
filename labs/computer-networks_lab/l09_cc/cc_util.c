/* cc_util.c: Lab 9, given. The queue of packets that CoDel manages. */
#include "cc.h"

void fifo_push(struct fifo *q, struct qpkt p) {
    q->p[(q->head + q->n++) % QCAP] = p;
    q->bytes += p.bytes;
}

int fifo_pop(struct fifo *q, struct qpkt *p) {
    if (q->n == 0)
        return 0;
    *p = q->p[q->head];
    q->head = (q->head + 1) % QCAP, q->n--;
    q->bytes -= p->bytes;
    return 1;
}
