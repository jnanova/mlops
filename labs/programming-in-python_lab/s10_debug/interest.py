"""The value of a deposit, year by year. The result is a little too small."""


# TODO 10.6: Follow the loop with the debugger, count its rounds, and correct the function
def value_after(deposit, rate, years):
    """The value of a deposit after some years at a rate in per cent."""
    amount = deposit
    for year in range(1, years):
        amount = amount + amount * rate / 100
    return amount


if __name__ == "__main__":
    print(f"{value_after(1000, 10, 3):.2f}")
