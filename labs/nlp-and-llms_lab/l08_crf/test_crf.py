"""Tests of crf.py (Lab 8). Run: make test (or python3 test_crf.py)."""
import gzip
import itertools
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import crf as R  # noqa: E402

# 8.1
d = tempfile.mkdtemp()
p = os.path.join(d, "t.iob2.gz")
with gzip.open(p, "wt", encoding="utf-8") as f:
    f.write("# text = Iguazu Falls\n1\tIguazu\tB-LOC\t-\tx\n2\tFalls\tI-LOC\t-\tx\n\n# c\n1\tHi\tO\t-\t-\n")
check_eq(R.read_iob2(p), [(["Iguazu", "Falls"], ["B-LOC", "I-LOC"]), (["Hi"], ["O"])], "two sentences")

# 8.2, 8.3
check_eq(R.spans(["B-PER", "I-PER", "O", "B-LOC"]), {("PER", 0, 2), ("LOC", 3, 4)}, "two entities")
check_eq(R.spans(["I-ORG", "I-ORG", "B-ORG"]), {("ORG", 0, 2), ("ORG", 2, 3)}, "an I- at the start begins one")
check_eq(R.spans(["B-PER", "I-LOC"]), {("PER", 0, 1), ("LOC", 1, 2)}, "an I- of another type begins one")
check_eq(R.spans(["O", "O"]), set(), "none")
gold = [["B-PER", "I-PER", "O", "B-LOC"], ["B-ORG", "O"]]
pred = [["B-PER", "O", "O", "B-LOC"], ["B-ORG", "B-LOC"]]
pr, rc, f1 = R.span_prf(gold, pred)
check(abs(pr - 2 / 4) < 1e-12 and abs(rc - 2 / 3) < 1e-12 and abs(f1 - 2 * pr * rc / (pr + rc)) < 1e-12,
      "half of the found entities are right, two of the three true ones found")
check_eq(R.span_prf([["O"]], [["O"]]), (0.0, 0.0, 0.0), "no entities: zeros")

# 8.4
for w, s in [("Iguazu", "Xxx"), ("IBM", "XX"), ("2024", "dd"), ("e-mail", "x-xx"), ("McDonald's", "XxXxx'x")]:
    check_eq(R.shape(w), s, "the shape of %s" % w)

# 8.5 to 8.7, against every tag sequence
torch.manual_seed(0)
K, T = 3, 4
crf = R.CRF(K)
with torch.no_grad():
    crf.trans.normal_()
    crf.start.normal_()
    crf.end.normal_()
em = torch.randn(2, T, K)
mask = torch.tensor([[True] * 4, [True, True, False, False]])


def brute(b):
    n = int(mask[b].sum())
    best, scores = None, []
    for y in itertools.product(range(K), repeat=n):
        s = crf.start[y[0]] + crf.end[y[-1]] + sum(em[b, t, y[t]] for t in range(n)) + sum(
            crf.trans[y[t - 1], y[t]] for t in range(1, n))
        scores.append(s)
        if best is None or s > best[0]:
            best = (s, list(y))
    return torch.logsumexp(torch.stack(scores), 0), best


tags = torch.tensor([[0, 1, 2, 1], [2, 2, 0, 0]])
sc = R.crf_score(em, tags, mask, crf)
want1 = crf.start[2] + em[1, 0, 2] + em[1, 1, 2] + crf.trans[2, 2] + crf.end[2]
check(torch.allclose(sc[1], want1), "the score of a sentence of two words (padding ignored)")
lz = R.crf_log_z(em, mask, crf)
dec = R.crf_decode(em, mask, crf)
for b in range(2):
    z, (_, y) = brute(b)
    check(torch.allclose(lz[b], z, atol=1e-5), "log Z of sentence %d = log of the sum over all sequences" % b)
    check_eq(dec[b], y, "the decoded tags of sentence %d = the best of all sequences" % b)
check(bool((R.crf_score(em, tags, mask, crf) <= lz + 1e-6).all()), "no score is above log Z")

# 8.8
torch.manual_seed(0)
for use_crf in (True, False):
    m = R.Tagger(20, 5, 3, use_crf)
    w = torch.randint(1, 20, (4, 6))
    s = torch.randint(1, 5, (4, 6))
    y = torch.randint(0, 3, (4, 6))
    mk = torch.ones(4, 6, dtype=torch.bool)
    mk[1, 4:] = False
    opt = torch.optim.Adam(m.parameters(), lr=0.05)
    first = m.loss(w, s, y, mk).item()
    for _ in range(60):
        opt.zero_grad()
        loss = m.loss(w, s, y, mk)
        loss.backward()
        opt.step()
    got = m.predict(w, s, mk)
    check(loss.item() < 0.3 * first and got[1] == y[1, :4].tolist(), "the %s learns 4 sentences by heart" % (
        "CRF tagger" if use_crf else "softmax tagger"))

report("test_crf")
