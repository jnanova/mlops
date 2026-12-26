/* race.c: a data race, for ThreadSanitizer to find (given).
 *     ./race              four threads add to one counter without a lock: the total comes out short
 *     make tsan_race && ./tsan_race     ThreadSanitizer reports the race, with the two lines in conflict */
#include "thr.h"
#include <stdio.h>

int main(void) {
    for (int run = 0; run < 3; run++) {
        long r = count_racy(4, 1000000);
        printf("run %d: expected 4000000, got %ld (%ld updates lost)\n", run + 1, r, 4000000 - r);
    }
    return 0;
}
