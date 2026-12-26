/* bench_dynarray.c: the cost of growing a dynamic array by doubling and by adding 1000, with realloc and with a new
 * block and a copy at every change (Session 5). */
#include <stdio.h>
#include "bench.h"
#include "dynarray.h"

typedef struct { Growth g; int move; size_t n; DynArray d; } Job;

static void fill(void *arg) {
    Job *j = arg;
    da_free(&j->d);
    da_init(&j->d, j->g, 1000);
    j->d.always_move = j->move;
    for (size_t i = 0; i < j->n; i++)
        da_push(&j->d, (int)i);
}

int main(void) {
    printf("%-8s %-7s %9s %6s %10s %8s %8s\n", "growth", "method", "n", "grows", "copies/n", "moved", "ns/push");
    size_t sizes[] = {10000, 100000, 1000000, 10000000};
    for (int g = 0; g < 2; g++) {
        for (int mv = 0; mv < 2; mv++) {
            for (int k = 0; k < 4; k++) {
                Job j = {g == 0 ? GROW_DOUBLE : GROW_ADD, mv, sizes[k], {0}};
                if (j.g == GROW_ADD && j.n > 1000000)
                    continue;                      /* adding 1000 to ten million elements: far too many copies */
                da_init(&j.d, j.g, 1000);
                /* TODO 5.5: Time fill with best_of(5, ...) and print one row; the counts come from the last run */
                (void)fill;
                da_free(&j.d);
            }
        }
    }
    return 0;
}
