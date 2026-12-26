"""bench_heap.py: heaps measured in Python (Session 14), as bench_heap.c: building a heap by pushes and bottom up,
heapsort against sorted() and heapq, top-k against heapq.nlargest and a full sort, our Heap against heapq, and the
ten most frequent words of the corpus."""
import heapq
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
from bench import best_of  # noqa: E402
from rng import Rng  # noqa: E402
from heap import Counter, Heap, build_heap, heap_sort, heap_push, heap_pop, top_k  # noqa: E402


def make_input(n, order, r):
    """order 0: 0 .. n-1 shuffled (by r); 1: increasing; 2: decreasing. Items (pri, position), as in bench_heap.c."""
    if order == 0:
        p = list(range(n))
        r.shuffle(p)
    else:
        p = list(range(n)) if order == 1 else list(range(n - 1, -1, -1))
    return [(x, i) for i, x in enumerate(p)]


def pushes(items):
    h = Heap()
    for x in items:
        heap_push(h, x)
    return h.compares


def build(items):
    a, c = list(items), Counter()
    build_heap(a, c)
    return c.compares


def sort_ours(items):
    a, c = list(items), Counter()
    heap_sort(a, c)
    return c.compares


def sort_heapq(items):
    a = list(items)
    heapq.heapify(a)
    return [heapq.heappop(a) for _ in range(len(a))]


print("building a heap of n items: n pushes (each sifts up) against build_heap (bottom up); the times are the median "
      "of 3 runs")
print("%9s %11s %10s %10s %10s %10s" % ("n", "input", "push", "build", "push", "build"))
print("%9s %11s %10s %10s %10s %10s" % ("", "", "compares", "compares", "ns a key", "ns a key"))
print("%9s %11s %10s %10s" % ("", "", "a key", "a key"))
for n in (1000, 10000, 100000):
    r = Rng(27)
    for order in (0, 2):
        k = make_input(n, order, r)
        cp, cb = pushes(k), build(k)
        tp, tb = best_of(3, pushes, k), best_of(3, build, k)
        print("%9d %11s %10.2f %10.2f %10.0f %10.0f" % (n, "decreasing" if order else "random", cp / n, cb / n,
                                                        1e9 * tp / n, 1e9 * tb / n))

print("\nsorting n random items, in ms: our heap_sort, heapq (heapify, then n pops) and sorted()")
print("%9s %10s %10s %10s" % ("n", "heap_sort", "heapq", "sorted"))
for n in (10000, 100000):
    k = make_input(n, 0, Rng(28))
    th, tq, ts = best_of(3, sort_ours, k), best_of(3, sort_heapq, k), best_of(3, sorted, k)
    print("%9d %10.1f %10.1f %10.1f" % (n, 1e3 * th, 1e3 * tq, 1e3 * ts))

print("\nthe k largest of n = 1000000 random items, in ms: our top_k, heapq.nlargest and sorted(...)[:k]")
print("%9s %10s %12s %10s %10s" % ("k", "top_k", "compares", "nlargest", "sorted"))
print("%9s %10s %12s" % ("", "", "an item"))
n = 1000000
k_items = make_input(n, 0, Rng(29))
ts = best_of(3, lambda: sorted(k_items, reverse=True))
for k in (10, 100, 1000, 10000, 100000):
    c = Counter()
    out = top_k(k_items, k, c)
    assert out == heapq.nlargest(k, k_items)
    t1 = best_of(3, top_k, k_items, k, Counter())
    t2 = best_of(3, heapq.nlargest, k, k_items)
    print("%9d %10.0f %12.3f %10.0f %10.0f" % (k, 1e3 * t1, c.compares / n, 1e3 * t2, 1e3 * ts))

print("\na priority queue: n pushes of random items, then n pops, in ns an operation")
print("%9s %10s %10s" % ("n", "our Heap", "heapq"))


def ours(items):
    h = Heap()
    for x in items:
        heap_push(h, x)
    while h.a:
        heap_pop(h)


def theirs(items):
    h = []
    for x in items:
        heapq.heappush(h, x)
    while h:
        heapq.heappop(h)


for n in (10000, 100000):
    k = make_input(n, 0, Rng(30))
    t1, t2 = best_of(3, ours, k), best_of(3, theirs, k)
    print("%9d %10.0f %10.0f" % (n, 1e9 * t1 / (2 * n), 1e9 * t2 / (2 * n)))
lst = make_input(100000, 0, Rng(30))
size = sys.getsizeof(lst) + sum(sys.getsizeof(t) + sys.getsizeof(t[0]) + sys.getsizeof(t[1]) for t in lst)
print("memory of 100000 items (pri, position) in a list, by sys.getsizeof: %.1f bytes an item (in C an Item is 16 "
      "bytes)" % (size / 100000))
print("  the list slot %d, the tuple %d, and two ints of %d each" % (8, sys.getsizeof(lst[0]), sys.getsizeof(10 ** 5)))

# the ten most frequent words of the corpus: (count, -line number), so that of two words with the same count the one
# that appeared first ranks higher
words, items = [], []
with open(os.path.join(HERE, "..", "data", "wordcounts.txt")) as f:
    for line in f:
        w, cnt = line.split()
        items.append((int(cnt), -len(words)))
        words.append(w)
c = Counter()
top = top_k(items, 10, c)
print("\nthe ten most frequent of the %d words of data/wordcounts.txt (%d comparisons)" % (len(words), c.compares))
for i, (cnt, v) in enumerate(top):
    print("%4d  %-12s %6d" % (i + 1, words[-v], cnt))
same = [words[-v] for _, v in top] == [w for w, _ in heapq.nlargest(10, zip(words, (x for x, _ in items)),
                                                                     key=lambda p: p[1])]
print("heapq.nlargest(10, ..., key=count) gives the same ten: %s" % same)
