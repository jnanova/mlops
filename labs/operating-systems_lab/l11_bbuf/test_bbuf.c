/* test_bbuf.c: the tests of Lab 11 (steps 11.1 to 11.5), in order. A watchdog stops a test that hangs. */
#include "bbuf.h"
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include "labtest.h"

static void on_alarm(int sig) {
    (void)sig;
    static const char msg[] = "test_bbuf: no progress for 30 s: a thread waits for ever (a lost wake-up?)\n";
    if (write(2, msg, sizeof msg - 1) < 0)
        _exit(2);
    _exit(1);
}

#define PER 20000                       /* items from each producer */

struct side {
    struct bbuf *b;
    int id;
    long sum, n;
};

static void *producer(void *arg) {
    struct side *s = arg;
    for (long i = 1; i <= PER; i++)     /* items are numbers, carried as pointers: never NULL */
        bb_put(s->b, (void *)(intptr_t)(s->id * 1000000 + i));
    return NULL;
}

static void *consumer(void *arg) {
    struct side *s = arg;
    void *item;
    while ((item = bb_get(s->b)) != NULL) {
        s->sum += (long)(intptr_t)item;
        s->n++;
    }
    return NULL;
}

/* np producers and nc consumers through a buffer of cap; checks that every item arrives exactly once. */
static int stress(int np, int nc, int cap) {
    struct bbuf b;
    bb_init(&b, cap);
    pthread_t tp[8], tc[8];
    struct side ps[8], cs[8];
    long want = 0;
    for (int i = 0; i < np; i++) {
        ps[i] = (struct side){.b = &b, .id = i + 1};
        want += (long)(i + 1) * 1000000 * PER + (long)PER * (PER + 1) / 2;
        pthread_create(&tp[i], NULL, producer, &ps[i]);
    }
    for (int i = 0; i < nc; i++) {
        cs[i] = (struct side){.b = &b};
        pthread_create(&tc[i], NULL, consumer, &cs[i]);
    }
    for (int i = 0; i < np; i++)
        pthread_join(tp[i], NULL);
    bb_close(&b);
    long sum = 0, n = 0;
    for (int i = 0; i < nc; i++) {
        pthread_join(tc[i], NULL);
        sum += cs[i].sum;
        n += cs[i].n;
    }
    bb_destroy(&b);
    return n == (long)np * PER && sum == want;
}

static void test_put(void) {
    SECTION("11.1 bb_put");
    struct bbuf b;
    bb_init(&b, 3);
    CHECK_INT(bb_put(&b, "x"), 0);
    CHECK_INT(bb_put(&b, "y"), 0);
    CHECK_INT(b.count, 2);
    CHECK_STR((char *)b.items[0], "x");
    CHECK_STR((char *)b.items[1], "y");
    b.closed = 1;                       /* as bb_close will do */
    CHECK_INT(bb_put(&b, "z"), -1);     /* closed: refused */
    CHECK_INT(b.count, 2);
    bb_destroy(&b);
}

static void test_get(void) {
    SECTION("11.2 bb_get");
    struct bbuf b;
    bb_init(&b, 2);
    for (int round = 0; round < 3; round++) {   /* the ring wraps round */
        bb_put(&b, "first");
        bb_put(&b, "second");
        CHECK_STR((char *)bb_get(&b), "first");  /* oldest first */
        CHECK_STR((char *)bb_get(&b), "second");
    }
    CHECK_INT(b.count, 0);
    bb_put(&b, "last");
    b.closed = 1;
    CHECK_STR((char *)bb_get(&b), "last");      /* closed, but what is in it is still delivered */
    CHECK(bb_get(&b) == NULL);                  /* closed and empty: NULL, at once */
    bb_destroy(&b);
    CHECK(stress(1, 1, 1));                     /* the smallest buffer: every put waits for a get */
}

static void test_close(void) {
    SECTION("11.3 bb_close");
    CHECK(stress(4, 4, 1));             /* with closing: consumers that wait must all wake up and stop */
    CHECK(stress(4, 2, 16));
    CHECK(stress(2, 4, 64));
    CHECK(stress(1, 8, 4));
}

static void test_parse(void) {
    SECTION("11.4 parse_parallel");
    struct grade_stats a, b;
    CHECK_INT(parse_serial("../data/products.csv", &a), 0);
    CHECK_INT(a.lines, 10600);
    for (int w = 1; w <= 4; w++) {
        CHECK_INT(parse_parallel("../data/products.csv", w, 16, w == 1 ? 1 : 100 * w - 99, &b), 0);
        int same = b.lines == a.lines;
        for (int k = 0; k < 6; k++)
            same &= b.n[k] == a.n[k] && b.with_sugars[k] == a.with_sugars[k]
                    && b.sugars[k] > a.sugars[k] - 1e-6 * a.sugars[k] - 1e-9
                    && b.sugars[k] < a.sugars[k] + 1e-6 * a.sugars[k] + 1e-9;
        CHECK(same);
    }
}

static struct sbuf sb;
static void *sproducer(void *arg) {
    for (long i = 1; i <= PER; i++)
        sb_put(&sb, (void *)(intptr_t)i);
    (void)arg;
    return NULL;
}

static void test_sbuf(void) {
    SECTION("11.5 sb_put");
    sb_init(&sb, 8);
    pthread_t t[3];
    for (int i = 0; i < 3; i++)
        pthread_create(&t[i], NULL, sproducer, NULL);
    long sum = 0;
    for (long i = 0; i < 3L * PER; i++)
        sum += (long)(intptr_t)sb_get(&sb);
    for (int i = 0; i < 3; i++)
        pthread_join(t[i], NULL);
    CHECK_INT(sum, 3L * PER * (PER + 1) / 2);
    int v;
    sem_getvalue(&sb.slots, &v);
    CHECK_INT(v, 8);                    /* every place free again */
    sb_destroy(&sb);
}

int main(void) {
    setvbuf(stdout, NULL, _IONBF, 0);
    signal(SIGALRM, on_alarm);
    alarm(30);
    test_put();
    test_get();
    test_close();
    test_parse();
    test_sbuf();
    return report("test_bbuf");
}
