"""The fast prime test of Session 7. It is right: do not change it. Your test goes into test_prime.py."""


def is_prime(n):
    """True if the whole number n is prime."""
    if n < 2:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d = d + 1
    return True
