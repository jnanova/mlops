/* rng.h: the random numbers of the lab (C11, header only). The generator is SplitMix64, written the same way in
 * rng.py, so that a C program and a Python program given the same seed make exactly the same input data.
 *
 *   rng_seed(s)        start the sequence from seed s
 *   rng_next()         the next 64-bit number
 *   rng_below(n)       a number in 0 .. n-1 (n > 0), by rejection, so every value is equally likely
 */
#ifndef RNG_H
#define RNG_H
#include <stdint.h>

extern uint64_t rng_state_;     /* defined in labcommon.c: one generator for the whole program */

static inline void rng_seed(uint64_t s) { rng_state_ = s; }

static inline uint64_t rng_next(void) {
    uint64_t z = (rng_state_ += 0x9E3779B97F4A7C15ULL);
    z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL;
    z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL;
    return z ^ (z >> 31);
}

static inline uint64_t rng_below(uint64_t n) {
    uint64_t limit = UINT64_MAX - UINT64_MAX % n;    /* largest multiple of n: reject above it */
    uint64_t x;
    do x = rng_next(); while (x >= limit);
    return x % n;
}
#endif
