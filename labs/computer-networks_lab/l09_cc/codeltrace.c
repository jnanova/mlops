/* codeltrace.c: CoDel at work, in a simulation (given), built on step 9.3. Packets of 1500 bytes arrive at 10.5
 * Mbit/s, steadily, for 3 seconds, at a link of 10 Mbit/s: the queue can only grow. With a plain queue (drop-tail,
 * at most 100 packets) the delay climbs to 120 ms and stays; with CoDel the first drops come 100 ms apart, then
 * closer and closer (100/sqrt(count) ms), until they match the excess and the delay comes back near the target.
 */
#include "cc.h"
#include <math.h>
#include <stdio.h>

static struct fifo q;

static void run(int use_codel) {
    const double arrive = 1500 * 8 / 10.5e6, serve = 1500 * 8 / 10e6, end = 3.0;
    struct codel c = {0};
    q = (struct fifo){0};
    long id = 0, tail_drops = 0, shown = 0;
    double next_arrival = 0, next_service = 0, last_drop = 0, report = 0.5, delay = 0;
    printf("%s\n", use_codel ? "== CoDel (target 5 ms, interval 100 ms)" : "== drop-tail, at most 100 packets");
    while (next_service < end) {
        if (next_arrival <= next_service) {            /* the next event is an arrival */
            if (!use_codel && q.n >= 100)
                tail_drops++;
            else
                fifo_push(&q, (struct qpkt){.enq = next_arrival, .bytes = 1500, .id = id});
            id++;
            next_arrival += arrive;
            continue;
        }
        double now = next_service;                     /* the link is free: the next packet, if any */
        struct qpkt p;
        long before = c.drops;
        int got = use_codel ? codel_dequeue(&c, &q, now, &p) : fifo_pop(&q, &p);
        if (got)
            delay = (now - p.enq) * 1000;
        if (use_codel && c.drops > before && shown < 8) {
            for (long d = before + 1; d <= c.drops && shown < 8; d++, shown++) {
                printf("  drop %ld at %6.1f ms", d, now * 1000);
                if (shown > 0)
                    printf(", %5.1f ms after the last one", (now - last_drop) * 1000);
                printf("\n");
                last_drop = now;
            }
        }
        if (now >= report) {
            printf("  at %.1f s: %3d packets queued, the last one sent waited %5.1f ms\n", report, q.n, delay);
            report += 0.5;
        }
        next_service += serve;
    }
    printf("  dropped %ld of %ld packets\n", use_codel ? c.drops : tail_drops, id);
}

int main(void) {
    run(0);
    run(1);
    return 0;
}
