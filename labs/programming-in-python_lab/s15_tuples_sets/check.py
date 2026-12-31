"""The checks of Session 15. Run:  python3 check.py   or, for one step,  python3 check.py 15.4"""
import os
import sys

sys.path.insert(0, os.path.join("..", "common"))
from checker import close, equal, load, main, run, step, true

F = "tuples_sets.py"


@step("15.1", F)
def min_max():
    f = load("tuples_sets").min_max
    for v, want in [([4, 9, 2, 7], (2, 9)), ([5], (5, 5)), ([-3, -8], (-8, -3)), ([1, 2, 3], (1, 3))]:
        equal(f(v), want, "min_max(%s)" % v)


@step("15.2", F)
def distance():
    f = load("tuples_sets").distance
    for p, q, want in [((0, 0), (3, 4), 5), ((1, 2, 3), (1, 2, 3), 0), ((1, 1, 1, 1), (2, 2, 2, 2), 2), ([5], [2], 3)]:
        close(f(p, q), want, "distance(%s, %s)" % (p, q))


@step("15.3", F)
def nearest():
    f = load("tuples_sets").nearest
    pts = [(0, 0), (4, 4), (1, 5), (4, 4)]
    for p, want in [((0, 1), 0), ((3, 4), 1), ((1, 4), 2), ((9, 9), 1), ((2, 2), 0)]:
        equal(f(p, pts), want, "nearest(%s, %s)" % (p, pts))
    run("flower.py", shows=["nearest: versicolor"])


@step("15.4", F)
def common_words():
    f = load("tuples_sets").common_words
    equal(f("the sky is wide and the sea is deep", "the deep sea"), ["deep", "sea", "the"],
          'common_words("the sky is wide and the sea is deep", "the deep sea")')
    equal(f("one two", "three"), [], 'common_words("one two", "three")')


@step("15.5", F)
def jaccard():
    f = load("tuples_sets").jaccard
    for a, b, want in [({1, 2, 3}, {2, 3, 4}, 0.5), ({1}, {2}, 0), ({1, 2}, {1, 2}, 1), ({1, 2, 3, 4}, {4}, 0.25)]:
        close(f(a, b), want, "jaccard(%s, %s)" % (a, b))


@step("15.6", F)
def first_repeated():
    f = load("tuples_sets").first_repeated
    equal(f([3, 1, 4, 1, 3]), 1, "first_repeated([3, 1, 4, 1, 3])")
    equal(f("abcd"), None, 'first_repeated("abcd")')
    equal(f(["a", "a"]), "a", 'first_repeated(["a", "a"])')
    equal(f(list(range(200000)) + [7]), 7, "first_repeated(0 to 199999, then 7)")


@step("15.7", F)
def split_data():
    f = load("tuples_sets").split_data
    items = list(range(50))
    result = f(items, 0.2, 7)
    true(isinstance(result, tuple) and len(result) == 2, "split_data should return two lists: return train, test")
    train, test = result
    equal((len(train), len(test)), (40, 10), "the lengths of train and test for 50 items and a share of 0.2")
    equal(sorted(train + test), items, "train and test together, sorted")
    equal(items, list(range(50)), "the list items after the call")
    equal(f(items, 0.2, 7), (train, test), "a second split with the same seed")
    true(f(items, 0.2, 8) != (train, test), "a split with another seed should be another split")
    true(test != sorted(test), "the items should be shuffled before the cut")


main()
