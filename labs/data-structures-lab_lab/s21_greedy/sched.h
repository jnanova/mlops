/* sched.h: interval scheduling by earliest finish time (Session 21). A request wants a
 * resource from its start to its end, the half-open interval [start, end), start < end.
 * Two requests are compatible if their intervals do not overlap, so one may start
 * exactly when another ends. */
#ifndef SCHED_H
#define SCHED_H
#include <stddef.h>

typedef struct {
    int start, end;             /* [start, end) */
    int id;                     /* its number, such as 7 for m07 */
} Request;

/* Sorts r[0..n-1] by end (equal ends by start, then by id), then takes each request
 * that starts when the last one taken has ended: a largest set of pairwise compatible
 * requests. Writes their ids into out, in order of time; returns how many. */
size_t schedule(Request *r, size_t n, int *out);

/* The size of a largest compatible set, by a search of every compatible subset:
 * a check for small n (n <= 25). */
size_t schedule_brute(const Request *r, size_t n);
#endif
