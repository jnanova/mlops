"""The checks of Session 23. Run:  python3 check.py   or, for one step,  python3 check.py 23.4"""
import os
import random
import sys

sys.path.insert(0, os.path.join("..", "common"))
from checker import close, equal, load, main, raises, run, step, true


@step("23.1", "vector.py")
def add():
    V = load("vector").Vector
    a, b = V([1, 2, 3]), V([10, 20, 30])
    equal(a + b, V([11, 22, 33]), "Vector([1, 2, 3]) + Vector([10, 20, 30])")
    equal(a, V([1, 2, 3]), "the first vector after the addition")
    raises(ValueError, lambda: a + V([1]))


@step("23.2", "vector.py")
def mul():
    V = load("vector").Vector
    equal(V([1, -2]) * 3, V([3, -6]), "Vector([1, -2]) * 3")
    equal(V([5, 5]) - V([1, 7]), V([4, -2]), "Vector([5, 5]) - Vector([1, 7])")


@step("23.3", "vector.py")
def length():
    V = load("vector").Vector
    close(abs(V([3, 4])), 5, "abs(Vector([3, 4]))")
    close(abs(V([1, 1, 1, 1])), 2, "abs(Vector([1, 1, 1, 1]))")


@step("23.4", "flowers.py")
def flower():
    m = load("flowers")
    f = m.Flower(5.1, 3.5, 1.4, 0.2, "setosa")
    equal(repr(f), "Flower(sepal_length=5.1, sepal_width=3.5, petal_length=1.4, petal_width=0.2, species='setosa')",
          "a flower as text")
    equal(f.point(), (5.1, 3.5, 1.4, 0.2), "point() of that flower")
    true(f == m.Flower(5.1, 3.5, 1.4, 0.2, "setosa"), "two flowers with equal values should be equal")
    all_flowers = m.read_flowers("../data/iris.csv")
    equal(len(all_flowers), 150, "the number of flowers in iris.csv")


@step("23.5", "models.py")
def accuracy():
    M = load("models").MajorityModel()
    M.fit([(0,), (1,), (2,)], ["a", "b", "a"])
    close(M.accuracy([(5,), (6,), (7,), (8,)], ["a", "b", "b", "b"]), 0.25, "the accuracy of a majority model on 1 a and 3 b")


@step("23.6", "models.py")
def nearest():
    M = load("models").NearestNeighbour()
    M.fit([(0, 0), (4, 4), (1, 5)], ["low", "high", "left"])
    for p, want in [((1, 0), "low"), ((3, 5), "high"), ((0, 4), "left")]:
        equal(M.predict(p), want, "predict(%s) with the points (0, 0) low, (4, 4) high, (1, 5) left" % (p,))


@step("23.7", "models.py")
def perceptron():
    m = load("models")
    M = m.Perceptron(epochs=1)
    M.fit([(1.0, 2.0), (3.0, 1.0)], ["yes", "no"])
    close(M.weights + [M.bias], [-2.0, 1.0, 0.0], "weights and bias after one epoch with (1, 2) yes and (3, 1) no")
    rng = random.Random(5)
    pts = [(rng.uniform(-1, 1), rng.uniform(-1, 1)) for _ in range(300)]
    pts = [p for p in pts if abs(p[0] - 2 * p[1] + 0.3) > 0.15]
    labels = ["yes" if p[0] - 2 * p[1] + 0.3 > 0 else "no" for p in pts]
    M = m.Perceptron(epochs=100)
    M.fit(pts, labels)
    close(M.accuracy(pts, labels), 1, "the accuracy on points that a line divides")
    run("compare.py", shows=["Perceptron"])


main()
