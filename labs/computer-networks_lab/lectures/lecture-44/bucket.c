/* bucket.c: a token bucket of 20 tokens refilled at 10 a second, offered a burst of 50 requests at t = 1 s and
 * then 20 requests a second from t = 3 s to t = 7 s; what it accepts and refuses in each second */
#include <stdio.h>

struct bucket { double tokens, size, rate, last; };

static int allow(struct bucket *b, double now) {      /* 1: accept the request; 0: refuse it (HTTP 429) */
    b->tokens += (now - b->last) * b->rate;            /* refill for the time since the last request */
    if (b->tokens > b->size)
        b->tokens = b->size;                           /* a full bucket holds no more */
    b->last = now;
    if (b->tokens < 1)
        return 0;
    b->tokens -= 1;
    return 1;
}

int main(void) {
    struct bucket b = {.tokens = 20, .size = 20, .rate = 10, .last = 0};
    int acc[9] = {0}, ref[9] = {0};
    for (int i = 0; i < 50; i++)                       /* the burst: 50 requests within 1 ms */
        allow(&b, 1.0 + i * 2e-5) ? acc[1]++ : ref[1]++;
    for (int k = 0; k < 80; k++) {                     /* 20 a second, evenly, for 4 s */
        double t = 3.0 + k * 0.05;
        allow(&b, t) ? acc[(int)t]++ : ref[(int)t]++;
    }
    printf("second   accepted  refused\n");
    for (int s = 0; s < 9; s++)
        if (acc[s] + ref[s])
            printf("%3d-%d %10d %8d\n", s, s + 1, acc[s], ref[s]);
    return 0;
}
