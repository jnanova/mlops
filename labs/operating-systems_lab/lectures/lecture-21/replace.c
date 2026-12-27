/* replace.c: page faults of OPT, FIFO, LRU and clock on a reference string, with a given number of frames */
#include <stdio.h>
#include <string.h>

enum { OPT, FIFO, LRU, CLOCK };
static const char *NAME[] = {"OPT", "FIFO", "LRU", "clock"};

static int faults(int policy, const int *ref, int n, int frames) {
    int page[8], when[8], used[8], hand = 0, k = 0, nf = 0;      /* when: loaded (FIFO) or last used (LRU) */
    for (int t = 0; t < n; t++) {
        int i, hit = -1;
        for (i = 0; i < k; i++)
            if (page[i] == ref[t])
                hit = i;
        if (hit >= 0) {
            if (policy == LRU)
                when[hit] = t;
            used[hit] = 1;
            continue;
        }
        nf++;
        if (k < frames) {                           /* a free frame */
            page[k] = ref[t], when[k] = t, used[k] = 1, k++;
            continue;
        }
        int v = 0;                                  /* choose the victim v */
        if (policy == FIFO || policy == LRU) {
            for (i = 1; i < k; i++)
                if (when[i] < when[v])
                    v = i;
        } else if (policy == OPT) {
            int far = -1;
            for (i = 0; i < k; i++) {
                int next = n;                       /* when page[i] is next used; n if never */
                for (int u = t + 1; u < n; u++)
                    if (ref[u] == page[i]) {
                        next = u;
                        break;
                    }
                if (next > far)
                    far = next, v = i;
            }
        } else {                                    /* clock: skip and clear frames used since the last pass */
            while (used[hand])
                used[hand] = 0, hand = (hand + 1) % k;
            v = hand, hand = (hand + 1) % k;
        }
        page[v] = ref[t], when[v] = t, used[v] = 1;
    }
    return nf;
}

static void table(const char *title, const int *ref, int n) {
    printf("%s:", title);
    for (int i = 0; i < n; i++)
        printf(" %d", ref[i]);
    printf("\n  frames    OPT   FIFO    LRU  clock\n");
    for (int f = 3; f <= 4; f++) {
        printf("  %6d", f);
        for (int p = OPT; p <= CLOCK; p++)
            printf(" %6d", faults(p, ref, n, f));
        printf("\n");
    }
}

int main(void) {
    int a[] = {7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1};
    int b[] = {1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5};
    table("string A", a, 20);
    table("string B", b, 12);
    printf("(policies: %s, %s, %s, %s)\n", NAME[0], NAME[1], NAME[2], NAME[3]);
    return 0;
}
