"""Input that is asked again until it is right."""


def ask_int(prompt, low, high):
    """Asks for a whole number from low to high until one is typed, and returns it."""
    # TODO 20.7: In an endless loop: try to convert; except ValueError, say what is wrong; return a number in the range
    raise NotImplementedError("TODO 20.7")


if __name__ == "__main__":
    month = ask_int("Month (1 to 12): ", 1, 12)
    print("Month number", month)
