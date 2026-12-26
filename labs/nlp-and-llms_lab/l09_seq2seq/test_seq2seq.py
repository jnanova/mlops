"""Tests of seq2seq.py (Lab 9). Run: make test (or python3 test_seq2seq.py)."""
import gzip
import math
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import seq2seq as Q  # noqa: E402

# 9.1
d = tempfile.mkdtemp()
p = os.path.join(d, "c.txt.gz")
with gzip.open(p, "wt", encoding="latin-1") as f:
    f.write("CAT 1 K AE1 T\nCAT 2 K AH0 T\nA. 1 EY1\nO'NEIL 1 OW0 N IY1 L\nKNIGHT 1 N AY1 T\n")
check_eq(Q.read_cmudict(p), {"cat": ["K", "AE", "T"], "knight": ["N", "AY", "T"]},
         "first pronunciations of words of letters only, without stress")

# 9.2
P = Q.positions(10, 8)
check(P.shape == (10, 8) and torch.allclose(P[0], torch.tensor([0, 1, 0, 1, 0, 1, 0, 1.0])), "position 0")
check(abs(P[3, 2].item() - math.sin(3 / 10000 ** (2 / 8))) < 1e-6 and abs(P[3, 3].item() - math.cos(
    3 / 10000 ** (2 / 8))) < 1e-6, "position 3, pair 1")

# 9.3
torch.manual_seed(0)
m = Q.G2P(10, 12, d=16, layers=1).eval()
src = torch.tensor([[1, 5, 6, 2, 0], [1, 7, 2, 0, 0]])
tgt = torch.tensor([[1, 4, 5, 6], [1, 8, 0, 0]])
out = m(src, tgt)
check_eq(tuple(out.shape), (2, 4, 12), "scores for every position")
t2 = tgt.clone()
t2[0, 3] = 9
check(torch.allclose(m(src, t2)[0, :3], out[0, :3], atol=1e-5), "a later phoneme does not change earlier scores")
s2 = src.clone()
s2[1, 3:] = 0
check(torch.allclose(m(s2, tgt)[1, :2], out[1, :2], atol=1e-5), "padding of the source is not attended to")

# 9.4, 9.5: a model trained to copy short strings
torch.manual_seed(0)
m = Q.G2P(8, 8, d=32, layers=1)
opt = torch.optim.Adam(m.parameters(), lr=3e-3)
g = torch.Generator().manual_seed(0)
for step in range(300):
    x = torch.randint(3, 8, (64, 4), generator=g)
    s = torch.cat([torch.full((64, 1), 1), x, torch.full((64, 1), 2)], 1)
    loss = torch.nn.functional.cross_entropy(m(s, s[:, :-1]).reshape(-1, 8), s[:, 1:].reshape(-1))
    opt.zero_grad()
    loss.backward()
    opt.step()
m.eval()
s = torch.tensor([[1, 3, 7, 5, 4, 2], [1, 6, 6, 3, 5, 2]])
gr = Q.greedy(m, s, max_len=8)
check(gr[:, 0].tolist() == [1, 1] and gr[0, 1:6].tolist() == [3, 7, 5, 4, 2] and gr[1, 1:6].tolist() == [6, 6, 3, 5, 2],
      "greedy copies after training")
check(gr.shape[1] <= 7, "it stops once every row has </s>")
b = Q.beam_search(m, s[:1], k=3, max_len=8)
check_eq(b, [1, 3, 7, 5, 4, 2], "beam search finds the same")

# 9.6
per, wer = Q.error_rates([["K", "AE", "T"], ["D", "AO", "G"]], [["K", "AH", "T"], ["D", "AO", "G"]])
check(abs(per - 1 / 6) < 1e-12 and wer == 0.5, "one phoneme of six wrong; one word of two")

# 9.7
ref = "the cat sat on the mat".split()
check(abs(Q.bleu([ref], [ref]) - 100) < 1e-9, "a perfect hypothesis")
check_eq(Q.bleu([ref], [["dog"]]), 0.0, "nothing in common")
hyp = "the cat sat on a mat".split()
p1, p2, p3, p4 = 5 / 6, 3 / 5, 2 / 4, 1 / 3
check(abs(Q.bleu([ref], [hyp]) - 100 * (p1 * p2 * p3 * p4) ** 0.25) < 1e-9, "BLEU-4 of one changed word")
check_eq(Q.bleu([ref], ["the cat on the sat mat".split()]), 0.0, "no 4-gram in common: BLEU-4 is 0")
check(abs(Q.bleu([ref], [hyp], n=2) - 100 * math.sqrt(p1 * p2)) < 1e-9, "BLEU-2 of the same pair")
short = "the cat".split()
check(abs(Q.bleu([ref], [short], n=2) - 100 * math.exp(1 - 6 / 2)) < 1e-9, "a short hypothesis pays the penalty")
check(abs(Q.bleu([ref], [["the", "the", "the"]], n=1) - 100 * (2 / 3) * math.exp(1 - 6 / 3)) < 1e-9,
      "clipped counts: 'the' counts twice at most")

report("test_seq2seq")
