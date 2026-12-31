"""The sum of the digits of a whole number. It gives a wrong number, without any message."""


# TODO 10.3: Print n and total in every round, find the wrong line, correct it, and remove the print
def digit_sum(n):
    """The sum of the digits of a whole number n >= 0."""
    total = 0
    while n > 0:
        total = total + n % 10
        n = n / 10
    return total


if __name__ == "__main__":
    print(digit_sum(2026))
