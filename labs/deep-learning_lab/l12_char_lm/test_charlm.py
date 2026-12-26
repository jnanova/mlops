"""Tests of charlm.py (Lab 12). Run: make test (or python3 test_charlm.py)."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402

from labtest import check, check_eq, raises, report  # noqa: E402
import charlm as C  # noqa: E402

# 12.1
v = C.CharVocab("salt, sugar\n")
check_eq(v.itos, ["\n", " ", ",", "a", "g", "l", "r", "s", "t", "u"], "the sorted characters")
check(torch.equal(v.encode("sat"), torch.tensor([7, 3, 8])) and v.decode([7, 3, 8]) == "sat", "encode and decode")
raises(KeyError, v.encode, "x")

# 12.2
check(abs(C.ngram_bits("aaaa", "ab", 1, 2) - (-(math.log2(5 / 6) + math.log2(1 / 6)) / 2)) < 1e-12, "the unigram model")
tr = "abababab"
b2 = C.ngram_bits(tr, "abab", 2, 2)
pa = (4 + 1) / (8 + 2)
pba = (4 + 1) / (4 + 2)                  # count(ab) = 4, count(a first) = 4
pab = (3 + 1) / (3 + 2)                  # count(ba) = 3, count(b first) = 3
check(abs(b2 - (-(math.log2(pa) + math.log2(pba) + math.log2(pab) + math.log2(pba)) / 4)) < 1e-12, "the bigram model")
check(C.ngram_bits(tr, "abab", 2, 2) < C.ngram_bits(tr, "abab", 1, 2), "the bigram model knows that b follows a")

# 12.3
ids = torch.arange(100)
x, y = C.batches(ids, 8, 10, torch.Generator().manual_seed(0))
check(x.shape == (8, 10) and torch.equal(y, x + 1), "targets are the next characters")
check(int(y.max()) <= 99, "inside the stream")

# 12.4
torch.manual_seed(0)
m = C.CharGRU(10, 8, 16)
logits, h = m(torch.zeros(3, 5, dtype=torch.long))
check(logits.shape == (3, 5, 10) and h.shape == (1, 3, 16), "logits for every position; the state")
check(isinstance(m.gru, torch.nn.GRU) and m.gru.batch_first, "a GRU, batch first")

# 12.5
s = torch.randint(0, 10, (57,), generator=torch.Generator().manual_seed(1))
b = C.bits_per_char(m, s, 20, "cpu")
lg, _ = m(s[:-1].unsqueeze(0))
want = torch.nn.functional.cross_entropy(lg[0], s[1:]).item() / math.log(2)
check(abs(b - want) < 1e-5, "pieces with the state carried = the whole stream at once")
check(abs(C.bits_per_char(m, s, 7, "cpu") - want) < 1e-5, "whatever the length of the pieces")

# 12.6
vv = C.CharVocab("abc\n")
torch.manual_seed(0)
mm = C.CharGRU(len(vv), 4, 8)
out = C.sample(mm, vv, "ab", 30, 1.0, None, torch.Generator().manual_seed(0))
check(out.startswith("ab") and len(out) == 32 and set(out) <= set("abc\n"), "the prompt and 30 new characters")
check(out == C.sample(mm, vv, "ab", 30, 1.0, None, torch.Generator().manual_seed(0)), "the same generator, the same text")
cold = C.sample(mm, vv, "a", 40, 1e-4, None, torch.Generator().manual_seed(3))
check(cold == C.sample(mm, vv, "a", 40, 1e-4, None, torch.Generator().manual_seed(4)), "temperature near 0: greedy")
one = C.sample(mm, vv, "a", 20, 5.0, 1, torch.Generator().manual_seed(5))
check(one == cold[:21], "top-k = 1 is greedy at any temperature")
report("test_charlm")
