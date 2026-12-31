"""Three classifiers with the same methods: fit learns from points and labels, predict names a new point."""
import math
from collections import Counter


class Model:
    """What all the models share."""

    def fit(self, points, labels):
        raise NotImplementedError("each model has its own fit")

    def predict(self, point):
        raise NotImplementedError("each model has its own predict")

    def accuracy(self, points, labels):
        """The share of the points for which predict gives the right label."""
        # TODO 23.5: Count with self.predict: it works for every model that has a predict
        raise NotImplementedError("TODO 23.5")


class MajorityModel(Model):
    """Always names the label that was most frequent in training. Every other model must be better than this one."""

    def fit(self, points, labels):
        self.label = Counter(labels).most_common(1)[0][0]

    def predict(self, point):
        return self.label


class NearestNeighbour(Model):
    """Names the label of the nearest training point."""

    # TODO 23.6: fit keeps the points and the labels; predict looks for the nearest point with math.dist
    def fit(self, points, labels):
        raise NotImplementedError("TODO 23.6")
    
    def predict(self, point):
        raise NotImplementedError("TODO 23.6")


class Perceptron(Model):
    """Draws a line (in more dimensions, a plane) between two classes. It is a neuron whose output is yes or no."""

    def __init__(self, epochs=20):
        self.epochs = epochs

    def score(self, point):
        """The weighted sum of the inputs plus the bias."""
        return sum(w * x for w, x in zip(self.weights, point)) + self.bias

    def predict(self, point):
        """The class yes if the score is positive, else the class no."""
        return self.yes if self.score(point) > 0 else self.no

    def fit(self, points, labels):
        """Goes through the points self.epochs times. Whenever a point is named wrongly, moves the weights towards the
        point if its label is yes, and away from it if it is no; the bias changes by 1 in the same direction."""
        self.no, self.yes = sorted(set(labels))
        self.weights = [0.0] * len(points[0])
        self.bias = 0.0
        # TODO 23.7: Two loops; for a wrong answer, sign = 1 or -1; weight + sign * x for every weight
        raise NotImplementedError("TODO 23.7")
