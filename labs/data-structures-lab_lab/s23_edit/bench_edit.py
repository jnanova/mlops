"""bench_edit.py: the edit distance measured in Python (Session 23), as bench_edit.c with smaller sizes: three
alignments; the word error rate of a speech recogniser on data/asr.txt; a spelling corrector that looks for the
nearest words of data/vocab.txt; and the full table against two rows. The same functions compare letters and words,
because Python compares any two elements with ==."""
import os
import sys
import time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
from bench import best_of, peak_memory  # noqa: E402
from rng import Rng  # noqa: E402
from edit import edit_table, edit_align, edit_two_rows, edit_show  # noqa: E402

DATA = os.path.join(HERE, "..", "data")
D = edit_table("kitten", "sitting")                     # a step not written yet stops here
edit_align(D, "kitten", "sitting"), edit_two_rows("kitten", "sitting")
print("three best alignments, read back from the table (S substitute, D delete, I insert)")
for a, b in (("kitten", "sitting"), ("intention", "execution"), ("sunday", "saturday")):
    D = edit_table(a, b)
    print("%s to %s: %d edits" % (a, b, D[-1][-1]))
    print(edit_show(a, b, edit_align(D, a, b)))

# the word error rate: the same functions, on lists of words
print("\nwhat a speech recogniser heard, against the reference, in ../data/asr.txt: the first\n"
      "sentences that fit on a line with a word deleted and with a word inserted")
N = S = Dl = I = clean = nsent = 0
shown_d = shown_i = False
worst, worst_n = 0, 1
with open(os.path.join(DATA, "asr.txt")) as f:
    for line in f:
        if "|" not in line:
            continue
        ref, hyp = (part.split() for part in line.split("|"))
        D = edit_table(ref, hyp)
        ops = edit_align(D, ref, hyp)
        d, s, dl, ins = D[-1][-1], ops.count("S"), ops.count("D"), ops.count("I")
        nsent += 1
        N, S, Dl, I, clean = N + len(ref), S + s, Dl + dl, I + ins, clean + (d == 0)
        if d * worst_n > worst * len(ref):
            worst, worst_n = d, len(ref)
        shown = edit_show(ref, hyp, ops)
        if ((dl and not shown_d) or (ins and not shown_i)) and len(shown.split("\n")[0]) <= 79:
            print("sentence %d: %d words, %d error%s" % (nsent, len(ref), d, "" if d == 1 else "s"))
            print("\n".join("  " + row for row in shown.split("\n")))
            shown_d, shown_i = shown_d or dl > 0, shown_i or ins > 0
print("%d sentences, %d words in the references: %d substituted, %d deleted, %d inserted" % (nsent, N, S, Dl, I))
print("word error rate (S + D + I) / N = %d / %d = %.1f%%; %d sentences without an error;\n"
      "the worst sentence: %d errors in %d words (%.0f%%)" % (S + Dl + I, N, 100 * (S + Dl + I) / N, clean, worst,
                                                              worst_n, 100 * worst / worst_n))

# spelling: words of the vocabulary with one or two random edits, and the nearest words of the vocabulary
with open(os.path.join(DATA, "vocab.txt")) as f:
    vocab = f.read().split()
print("\nspelling: 30 words of ../data/vocab.txt with one random edit and 30 with two, each\n"
      "compared with all %d words; a word whose length differs from the typed one by more\n"
      "than the least distance so far is skipped, as it cannot be nearer" % len(vocab))
LET = "abcdefghijklmnopqrstuvwxyz"
alone, tied, other = [0] * 3, [0] * 3, [0] * 3
computed = 0
r = Rng(93)
t0 = time.perf_counter()
for q in range(60):
    edits = 1 if q < 30 else 2
    orig = r.below(len(vocab))
    typed = vocab[orig]
    for e in range(edits):
        n, op = len(typed), r.below(3)
        if op == 1 and n <= 1:
            op = 2
        if op == 0:                                     # substitute a letter by another
            pos, k = r.below(n), r.below(26)
            if typed[pos] == LET[k]:
                k = (k + 1) % 26
            typed = typed[:pos] + LET[k] + typed[pos + 1:]
        elif op == 1:                                   # delete a letter
            pos = r.below(n)
            typed = typed[:pos] + typed[pos + 1:]
        else:                                           # insert a letter
            pos, k = r.below(n + 1), r.below(26)
            typed = typed[:pos] + LET[k] + typed[pos:]
    best, near = 1 << 30, []
    for v, word in enumerate(vocab):
        if abs(len(word) - len(typed)) > best:
            continue
        d = edit_two_rows(typed, word)
        computed += 1
        if d < best:
            best, near = d, []
        if d == best:
            near.append(v)
    if near == [orig]:
        alone[edits] += 1
    elif orig in near:
        tied[edits] += 1
    else:
        other[edits] += 1
    if q in (0, 1, 30, 31):
        print("  %s typed for %s: nearest %s%s (distance %d)" % (typed, vocab[orig], ", ".join(vocab[v] for v in
                                                                 near[:4]), " and more" if len(near) > 4 else "",
                                                                best))
t = time.perf_counter() - t0
for e in (1, 2):
    print("%-10s the word itself nearest, alone %2d, with others %2d; another word nearer %2d"
          % ("one edit:" if e == 1 else "two edits:", alone[e], tied[e], other[e]))
print("%d distances computed of %d; %.2f ms a word typed, %.0f ns a distance" % (computed, 60 * len(vocab),
                                                                             1e3 * t / 60, 1e9 * t / computed))

# the full table against two rows
print("\nthe edit distance of two random strings of DNA of n letters each; median of 3 runs")
print("%8s %8s %12s %12s %12s %12s" % ("n", "distance", "table ms", "two rows ms", "table MB", "two rows kB"))
r = Rng(94)
for n in (250, 500, 1000, 2000):
    x = "".join("acgt"[r.below(4)] for _ in range(n))
    y = "".join("acgt"[r.below(4)] for _ in range(n))
    tr = best_of(3, edit_two_rows, x, y)
    tt = best_of(3, edit_table, x, y)
    d = edit_two_rows(x, y)
    if edit_table(x, y)[n][n] != d:
        print("the table and two rows disagree")
    if n == 1000:
        _, mt = peak_memory(edit_table, x, y)
        _, mr = peak_memory(edit_two_rows, x, y)
    print("%8d %8d %12.2f %12.2f %12s %12s" % (n, d, 1e3 * tt, 1e3 * tr, "%.1f" % (mt / 1e6) if n == 1000 else "-",
                                             "%.1f" % (mr / 1e3) if n == 1000 else "-"))
print("(MB and kB: the memory of the lists for n = 1000, measured by tracemalloc)")
print()
