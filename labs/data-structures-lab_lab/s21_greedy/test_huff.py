"""test_huff.py: tests of huff.py (Session 21). The random tests use the same seeds as test_huff.c and must find the
same totals, so the two programs build the same codes."""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
sys.path.insert(0, os.path.join(HERE, "..", "s14_heap"))
from labtest import check, check_eq, report  # noqa: E402
from rng import Rng  # noqa: E402
from huff import huff_count, huff_build, huff_codes, huff_bits, huff_encode, pack_bits, huff_decode  # noqa: E402


def cost_two_queues(freq):
    """The cost of an optimal code by another method (Exercise E5.4 of the theory course): with the leaves sorted by
    frequency, the trees are made in increasing order of weight, so two queues replace the heap."""
    a, b, ia, ib, cost = sorted(f for f in freq if f > 0), [], 0, 0, 0
    while (len(a) - ia) + (len(b) - ib) > 1:
        x = []
        for _ in range(2):
            if ib == len(b) or (ia < len(a) and a[ia] <= b[ib]):
                x.append(a[ia])
                ia += 1
            else:
                x.append(b[ib])
                ib += 1
        b.append(x[0] + x[1])
        cost += x[0] + x[1]
    return cost


def round_trip(text):
    """Encodes and decodes text: (the decoded text is text and the bits are huff_bits, the number of bits)."""
    freq = huff_count(text)
    h = huff_build(freq)
    huff_codes(h)
    bits = huff_encode(h, text)
    return huff_decode(h, bits) == text and len(bits) == huff_bits(h, freq), len(bits), h


# the six letters of Lecture 32: a 45, b 13, c 12, d 16, e 9, f 5 (thousands)
freq = [0] * 256
for i, f in enumerate([45, 13, 12, 16, 9, 5]):
    freq[ord("a") + i] = f
h = huff_build(freq)
check_eq((len(h.node), h.node[h.root][0]), (11, 100), "the lecture's tree")
huff_codes(h)
check_eq([h.code[ord(c)] for c in "abcdef"], ["0", "101", "100", "111", "1101", "1100"], "the lecture's codewords")
check_eq(huff_bits(h, freq), 224, "its cost")

# abracadabra; an empty text; one distinct byte; every byte once
check_eq(round_trip(b"abracadabra")[:2], (True, 23), "abracadabra")
ok, bits, h = round_trip(b"")
check_eq((ok, bits, h.root), (True, 0, -1), "an empty text")
ok, bits, h = round_trip(b"zzzz")
check_eq((ok, bits, h.code[ord("z")]), (True, 4, "0"), "one distinct byte")
ok, bits, h = round_trip(bytes(range(256)))
check_eq((ok, bits, len(h.code[0]) + len(h.code[255])), (True, 2048, 16), "every byte once")
check_eq(pack_bits("1100" + "1"), bytes([0b11001000]), "pack_bits")

# 200 random tables of frequencies (seed 81): the Kraft sum of the codeword lengths is exactly 1 (the tree is
# full), and the cost is that of the two-queue method
r, bad, total = Rng(81), 0, 0
for t in range(200):
    m = 2 + r.below(40)
    freq = [0] * 256
    for i in range(m):
        c = r.below(256)
        freq[c] += 1 + r.below(1000 if t % 2 else 1 << r.below(20))
    h = huff_build(freq)
    huff_codes(h)
    kraft = sum(2 ** (64 - len(w)) for w in h.code.values())
    if kraft != 2 ** 64 or huff_bits(h, freq) != cost_two_queues(freq):
        bad += 1
    total += huff_bits(h, freq) + max(len(w) for w in h.code.values())
check_eq((bad, total), (0, 152292013), "200 random tables")

# 100 random texts (seed 82) of up to 3000 bytes from alphabets of 1 to 60 bytes, some with a skewed spread
r, bad, total = Rng(82), 0, 0
for k in range(100):
    n = r.below(3001)
    m = 1 + r.below(60)
    t = bytes(r.below(m) if k % 2 else r.below(1 + r.below(m)) for _ in range(n))
    ok, bits, h = round_trip(t)
    bad += not ok
    total += bits
check_eq((bad, total), (0, 685689), "100 random texts")
report("test_huff")
