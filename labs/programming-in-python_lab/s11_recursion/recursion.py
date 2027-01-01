"""Functions that call themselves."""


def factorial(n):
    """n! = 1 * 2 * ... * n for a whole number n >= 0; 0! is 1."""
    # TODO 11.1: The case n == 0 needs no call; every other n uses the factorial of n - 1
    raise NotImplementedError("TODO 11.1")


def power(x, n):
    """x to the power of a whole number n >= 0, with few multiplications."""
    # TODO 11.2: Compute the power for n // 2 once and square it; for an odd n multiply by x once more
    raise NotImplementedError("TODO 11.2")


def gcd(a, b):
    """The greatest common divisor of two whole numbers >= 0, not both 0."""
    # TODO 11.3: If b is 0 the answer is a; else it is the greatest common divisor of b and a % b
    raise NotImplementedError("TODO 11.3")


def binary(n):
    """The binary form of a whole number n >= 0, as a string of 0s and 1s."""
    # TODO 11.4: The last digit is n % 2; the digits before it are the binary form of n // 2
    raise NotImplementedError("TODO 11.4")


def hanoi(n, start, goal, other):
    """Prints the moves that bring n discs from the peg start to the peg goal, and returns their number."""
    # TODO 11.5: Move n - 1 discs out of the way, move the largest disc and print it, move the n - 1 discs onto it
    raise NotImplementedError("TODO 11.5")


def fib(n):
    """The Fibonacci number F(n): F(0) = 0 and F(1) = 1; every other number is the
    sum of the two before it."""
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)


def fib_calls(n):
    """The number of calls of fib that fib(n) makes, itself included."""
    # TODO 11.6: One call for n < 2; else one, plus the calls for n - 1, plus the calls for n - 2
    raise NotImplementedError("TODO 11.6")


def in_carpet(r, c):
    """True if the point in row r and column c belongs to the carpet, False if it lies in one of its holes."""
    # TODO 11.7: The middle of a 3 by 3 block is a hole; else ask the same question about r // 3 and c // 3
    raise NotImplementedError("TODO 11.7")
