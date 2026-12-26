"""bench_huff.py: Huffman codes measured in Python (Session 21), as bench_huff.c: the code of data/corpus.txt
against a fixed-length code and the entropy, its codewords against the information of each byte, the time to
build, encode and decode, the cost of coding the corpus with the code of data/wordcounts.txt, and, for comparison,
the zlib compressor of the standard library."""
import math
import os
import sys
import zlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
sys.path.insert(0, os.path.join(HERE, "..", "s14_heap"))
from bench import best_of  # noqa: E402
from huff import huff_count, huff_build, huff_codes, huff_bits, huff_encode, pack_bits, huff_decode  # noqa: E402


def show(c):
    return {32: "space", 10: "newline"}.get(c, chr(c))


def build(text):
    freq = huff_count(text)
    h = huff_build(freq)
    huff_codes(h)
    return h, freq


h, freq = build(b"aabc")                                # a step not written yet stops the benchmark here
text = open(os.path.join(HERE, "..", "data", "corpus.txt"), "rb").read()
n = len(text)
h, freq = build(text)
m = sum(1 for f in freq if f > 0)
H = -sum(f / n * math.log2(f / n) for f in freq if f > 0)
fixed = (m - 1).bit_length()
bits = huff_bits(h, freq)
print("../data/corpus.txt: %d bytes, %d distinct; the heap made %d comparisons" % (n, m, h.compares))
print("%-26s %12s %12s" % ("", "bits a byte", "bytes"))
print("%-26s %12d %12d" % ("as stored (ASCII)", 8, n))
print("%-26s %12d %12d" % ("fixed-length code", fixed, (n * fixed + 7) // 8))
print("%-26s %12.4f %12d" % ("Huffman code", bits / n, (bits + 7) // 8))
print("%-26s %12.4f %12.0f" % ("entropy", H, math.ceil(H * n / 8)))
z = zlib.compress(text, 9)
print("%-26s %12.4f %12d" % ("zlib, level 9", 8 * len(z) / n, len(z)))

print("\nthe code, most frequent byte first: count, probability p, information -log2 p,\nand the codeword")
for c in sorted((c for c in range(256) if freq[c] > 0), key=lambda c: (-freq[c], c)):
    p = freq[c] / n
    print("%-8s %7d %8.5f %7.3f  %s" % (show(c), freq[c], p, -math.log2(p), h.code[c]))

tb = best_of(5, build, text)
te = best_of(5, huff_encode, h, text)
s = huff_encode(h, text)
td = best_of(5, huff_decode, h, s)
tp = best_of(5, pack_bits, s)
print("\nmedian of 5 runs: count, build and codewords %.2f ms; encode %.2f ms (%.1f MB/s);\n"
      "decode %.2f ms (%.1f MB/s); decoded text %s the corpus" % (1e3 * tb, 1e3 * te, n / te / 1e6, 1e3 * td,
                                                             n / td / 1e6, "equal to" if huff_decode(h, s) == text
                                                             else "DIFFERENT FROM"))
print("the bits as a string of 0s and 1s: %d bytes; packed: %d bytes (packing %.2f ms)"
      % (len(s), len(pack_bits(s)), 1e3 * tp))

h2, f2 = build(open(os.path.join(HERE, "..", "data", "wordcounts.txt"), "rb").read())
print("\nthe code of ../data/wordcounts.txt (each word of the corpus once, with its count)")
missing = sum(1 for c in range(256) if freq[c] > 0 and c not in h2.code)
if missing:
    print("lacks %d of the bytes of the corpus" % missing)
else:
    print("codes the corpus in %.4f bits a byte, %.2f%% more than the corpus's own code"
          % (huff_bits(h2, freq) / n, 100 * (huff_bits(h2, freq) / bits - 1)))
print()
