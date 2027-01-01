"""The mean and the standard deviation of numbers that arrive one at a time and are not kept."""


class RunningStats:
    """Knows how many numbers came, their mean, and the sum of the squares of their distances from the mean."""

    def __init__(self):
        self.count = 0
        self.mean = 0.0
        self.squares = 0.0

    def add(self, x):
        """Takes one more number into account (the method of Welford)."""
        # TODO 22.6: With d = x - old mean: the mean grows by d / count, the squares by d * (x - new mean)
        raise NotImplementedError("TODO 22.6")

    def std(self):
        """The standard deviation: the square root of the mean of the squares. ValueError if no number has come."""
        # TODO 22.7: Refuse an empty sample; then one line
        raise NotImplementedError("TODO 22.7")
