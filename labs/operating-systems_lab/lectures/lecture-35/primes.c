/* primes.c: count the primes in [lo, hi), for Python to call through ctypes */
static int is_prime(long n) {
    if (n < 2)
        return 0;
    for (long d = 2; d * d <= n; d++)
        if (n % d == 0)
            return 0;
    return 1;
}

long count_primes(long lo, long hi) {
    long found = 0;
    for (long n = lo; n < hi; n++)
        found += is_prime(n);
    return found;
}
