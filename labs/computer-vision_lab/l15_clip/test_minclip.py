"""Tests of minclip.py (Lab 15). Run: make test (or python3 test_minclip.py)."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import minclip as M  # noqa: E402

torch.manual_seed(15)

# The given helpers
check_eq(M.phrases("a small dog with a flat face, large eyes and a curled tail"),
         ["a small dog", "a flat face", "large eyes", "a curled tail"], "phrases of a plain description")
check_eq(M.phrases("a long low dog with short legs and a black, tan and white coat"),
         ["a long low dog", "short legs", "a black, tan and white coat"], "a list of colours stays one phrase")
check_eq(M.phrases("a cat with a cream body, darker face, ears and tail, and blue eyes"),
         ["a cat", "a cream body", "darker face, ears and tail", "blue eyes"], "a list of single words stays too")
rng = random.Random(0)
caps = [M.caption("Pug", "a small dog with a flat face and a curled tail", rng) for _ in range(200)]
check(all("a small dog" in c for c in caps), "every caption keeps the head phrase")
check(any("Pug" in c for c in caps) and any("Pug" not in c for c in caps), "the name is there only sometimes")
check(any(c.index("flat") < c.index("curled") for c in caps if "flat" in c and "curled" in c)
      and any(c.index("flat") > c.index("curled") for c in caps if "flat" in c and "curled" in c),
      "the phrases come in both orders")

# 15.1
vocab = M.build_vocab(["a small dog", "a small cat with blue eyes"])
check_eq(vocab["<pad>"], 0, "<pad> is 0")
check_eq(vocab["<unk>"], 1, "<unk> is 1")
ids = M.tokenize("A small, FLUFFY dog", vocab, 6)
check(ids.dtype == torch.long and ids.shape == (6,), "a long tensor of the given length")
check_eq(ids.tolist(), [vocab["a"], vocab["small"], 1, vocab["dog"], 0, 0], "case, punctuation, <unk> and padding")
check_eq(M.tokenize("a small dog a small cat", vocab, 4).tolist(),
         [vocab["a"], vocab["small"], vocab["dog"], vocab["a"]], "cut to the length")
check_eq(M.tokenize("", vocab, 3).tolist(), [0, 0, 0], "an empty text is all padding")

# 15.2
enc = M.TextEncoder(len(vocab), dim=32, length=12, layers=2, heads=4, out=16)
enc.eval()
batch = torch.stack([M.tokenize(t, vocab, 12) for t in ["a small dog", "a small cat with blue eyes"]])
out = enc(batch)
check(out.shape == (2, 16), "one row of `out` numbers per text")
check(torch.allclose(enc(batch[:1, :3]), out[:1], atol=1e-5), "padding changes nothing (mask and mean)")
other = batch.clone()
other[0, 5] = vocab["eyes"]                      # a word where there was padding
check(not torch.allclose(enc(other)[0], out[0], atol=1e-4), "a word in place of padding does change it")
with torch.no_grad():
    h = enc.norm(enc.enc(enc.tok(batch[:1, :3]) + enc.pos[:, :3]))
check(torch.allclose(enc.proj(h.mean(1)), out[:1], atol=1e-5), "the mean over the real words, then the projection")
enc.train()
enc(batch).sum().backward()
check(enc.tok.weight.grad is not None and enc.tok.weight.grad[vocab["dog"]].abs().sum() > 0, "gradients reach words")
check(enc.tok.weight.grad[0].abs().sum() == 0, "and never the padding word")

# 15.3
img, txt, s = torch.randn(5, 8), torch.randn(5, 8), 7.0
In, Tn = F.normalize(img, dim=1), F.normalize(txt, dim=1)
tot = 0.0
for i in range(5):
    tot -= math.log(math.exp(s * In[i] @ Tn[i]) / sum(math.exp(s * In[i] @ Tn[k]) for k in range(5)))
    tot -= math.log(math.exp(s * In[i] @ Tn[i]) / sum(math.exp(s * In[k] @ Tn[i]) for k in range(5)))
check(abs(M.clip_loss(img, txt, s).item() - tot / 10) < 1e-5, "one positive each: by a loop over rows and columns")
check(abs(M.clip_loss(img * 3, txt * 0.5, s).item() - tot / 10) < 1e-5, "only directions matter")
same = torch.tensor([[1, 1, 0, 0, 0]] * 2 + [[0, 0, 1, 0, 0]] + [[0, 0, 0, 1, 1]] * 2, dtype=torch.bool)
L = s * In @ Tn.T
want = 0.0
for i in range(5):
    pos = same[i].nonzero().flatten().tolist()
    want -= sum(F.log_softmax(L[i], 0)[j] for j in pos).item() / len(pos) / 10
    want -= sum(F.log_softmax(L[:, i], 0)[j] for j in pos).item() / len(pos) / 10
check(abs(M.clip_loss(img, txt, s, same).item() - want) < 1e-5, "several positives: the target spread over them")
e = torch.eye(6) * 2
check(M.clip_loss(e, e, 50.0) < 1e-3, "matching pairs, all others orthogonal: near 0")
check(M.clip_loss(e, e.roll(1, 0), 50.0) > 20, "every caption next to the wrong image: large")
x = torch.randn(4, 8, requires_grad=True)
M.clip_loss(x, torch.randn(4, 8), 10.0).backward()
check(x.grad is not None and x.grad.abs().sum() > 0, "the loss can be trained")

# 15.4
prompts = [["a small dog", "a small dog with blue eyes"], ["a small cat"]]
cls = M.class_embeddings(enc, prompts, vocab, 12)
check(cls.shape == (2, 16), "one embedding per class")
check(torch.allclose(cls.norm(dim=1), torch.ones(2), atol=1e-5), "unit length")
with torch.no_grad():
    one = F.normalize(enc(torch.stack([M.tokenize(t, vocab, 12) for t in prompts[0]])), dim=1)
check(torch.allclose(cls[0], F.normalize(one.mean(0), dim=0), atol=1e-5), "the mean of the unit embeddings")
check(not enc.training, "the encoder is left in eval mode")

# 15.5
c = torch.tensor([[1.0, 0.0], [0.0, 1.0], [-1.0, 0.0]])
im = torch.tensor([[2.0, 0.1], [0.1, 0.3], [-5.0, 1.0], [0.6, 0.8]])
check_eq(M.zero_shot(im, c).tolist(), [0, 1, 2, 1], "the closest class by cosine")
check_eq(M.zero_shot(im * 10, c * 0.1).tolist(), [0, 1, 2, 1], "lengths do not matter")

report("test_minclip")
