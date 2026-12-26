/* labcommon.c: the few variables shared by the headers of the lab (bench.h and rng.h). lab.mk links this file
 * into every program, so that all the files of a program use one generator and one set of memory counters. */
#include <stddef.h>
#include <stdint.h>

size_t heap_now = 0, heap_peak = 0, heap_calls = 0;
uint64_t rng_state_ = 0;
