"""The checks of Session 14. Run:  python3 check.py   or, for one step,  python3 check.py 14.3"""
import os
import random
import sys

sys.path.insert(0, os.path.join("..", "common"))
from checker import equal, load, main, step, true


class Watched(list):
    """A list that counts how often its elements are read."""
    reads = 0

    def __getitem__(self, i):
        Watched.reads += 1
        return list.__getitem__(self, i)


@step("14.1", "sorting.py")
def linear_search():
    f = load("sorting").linear_search
    for v, x, want in [([4, 7, 1, 7], 7, 1), ([4, 7, 1], 1, 2), ([4], 5, -1), ([], 5, -1), (["b", "a"], "b", 0)]:
        equal(f(v, x), want, "linear_search(%s, %r)" % (v, x))


@step("14.2", "sorting.py")
def binary_search():
    f = load("sorting").binary_search
    v = [2, 3, 5, 7, 11, 13, 17, 19]
    for k, x in enumerate(v):
        equal(f(v, x), k, "binary_search(%s, %d)" % (v, x))
    for x in (1, 4, 12, 20):
        equal(f(v, x), -1, "binary_search(%s, %d)" % (v, x))
    equal(f([], 3), -1, "binary_search([], 3)")
    w = Watched(range(0, 200000, 2))
    Watched.reads = 0
    equal(f(w, 77777), -1, "binary_search(the even numbers below 200000, 77777)")
    true(Watched.reads <= 60, "in a list of 100,000 numbers the search read %d elements; halving needs at most 17 rounds"
         % Watched.reads)


@step("14.3", "sorting.py")
def selection_sort():
    f = load("sorting").selection_sort
    for v in ([5, 2, 9, 1], [1], [], [3, 3, 1, 2, 3], list(range(20, 0, -1))):
        w = list(v)
        got = f(w)
        equal(w, sorted(v), "the list %s after selection_sort" % v)
        true(got is None, "selection_sort sorts the list itself and returns nothing")


@step("14.4", "sorting.py")
def shuffle():
    f = load("sorting").shuffle
    random.seed(14)
    seen = {}
    for _ in range(6000):
        w = [1, 2, 3]
        f(w)
        true(sorted(w) == [1, 2, 3], "after shuffle, [1, 2, 3] became %s: elements were lost" % w)
        seen[tuple(w)] = seen.get(tuple(w), 0) + 1
    equal(len(seen), 6, "the number of different orders of [1, 2, 3] in 6000 shuffles")
    for order, n in sorted(seen.items()):
        true(850 <= n <= 1150, "in 6000 shuffles of [1, 2, 3], the order %s came %d times; about 1000 are expected"
             % (list(order), n))


@step("14.5", "grid.py")
def make_grid():
    f = load("grid").make_grid
    g = f(2, 3)
    equal(g, [[0, 0, 0], [0, 0, 0]], "make_grid(2, 3)")
    equal(f(1, 2, 7), [[7, 7]], "make_grid(1, 2, 7)")
    g[0][1] = 5
    equal(g, [[0, 5, 0], [0, 0, 0]], "the grid after g[0][1] = 5 (are the rows different lists?)")


@step("14.6", "grid.py")
def neighbours():
    f = load("grid").neighbours
    g = [[1, 1, 0, 0], [0, 1, 0, 0], [1, 0, 0, 1]]
    want = [[2, 2, 2, 0], [4, 3, 3, 1], [1, 2, 2, 0]]
    for r in range(3):
        for c in range(4):
            equal(f(g, r, c), want[r][c], "neighbours of row %d, column %d in %s" % (r, c, g))


@step("14.7", "grid.py")
def life_step():
    f = load("grid").life_step
    blinker = [[0, 1, 0], [0, 1, 0], [0, 1, 0]]
    equal(f(blinker), [[0, 0, 0], [1, 1, 1], [0, 0, 0]], "one step after %s" % blinker)
    equal(blinker, [[0, 1, 0], [0, 1, 0], [0, 1, 0]], "the old grid after the step")
    block = [[0, 0, 0, 0], [0, 1, 1, 0], [0, 1, 1, 0], [0, 0, 0, 0]]
    equal(f(block), block, "one step after a block of four")
    equal(f([[1, 1, 1]]), [[0, 1, 0]], "one step after the grid [[1, 1, 1]] with one row")
    g = [[0] * 8 for _ in range(8)]
    for r, c in [(0, 1), (1, 2), (2, 0), (2, 1), (2, 2)]:
        g[r][c] = 1
    for _ in range(4):
        g = f(g)
    alive = [(r, c) for r in range(8) for c in range(8) if g[r][c]]
    equal(alive, [(1, 2), (2, 3), (3, 1), (3, 2), (3, 3)], "the living cells of a glider after 4 steps")


main()
