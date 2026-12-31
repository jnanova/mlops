"""A prime test that calls 9, 15 and 21 prime."""


# TODO 10.5: Correct the function; first say in one sentence why is_prime(9) is True
def is_prime(n):
    """True if the whole number n >= 2 is prime."""
    for d in range(2, n):
        if n % d == 0:
            return False
        else:
            return True
    return True


if __name__ == "__main__":
    for n in range(2, 30):
        if is_prime(n):
            print(n, end=" ")
    print()
