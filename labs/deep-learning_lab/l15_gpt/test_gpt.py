"""Tests of gpt.py (Lab 15). Run: make test (or python3 test_gpt.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402

from labtest import check, raises, report  # noqa: E402
import attn  # noqa: E402
import gpt as G  # noqa: E402

torch.manual_seed(0)
# 15.1
a = G.CausalSelfAttention(16, 4)
x = torch.randn(2, 9, 16)
y, (k, v) = a(x)
check(y.shape == (2, 9, 16) and k.shape == (2, 4, 9, 4) and v.shape == (2, 4, 9, 4), "outputs and the cache")
ref = attn.MultiHead(16, 4)
ref.load_state_dict(a.state_dict())
check(torch.allclose(y, ref(x, attn.causal_mask(9)), atol=1e-5), "= the multi-head attention of Lab 13, causal")
x2 = x.clone()
x2[:, 6:] += 3.0
check(torch.allclose(a(x2)[0][:, :6], y[:, :6], atol=1e-6), "the future does not reach the past")
y1, c1 = a(x[:, :5])
y2, c2 = a(x[:, 5:], c1)
check(torch.allclose(torch.cat([y1, y2], 1), y, atol=1e-5), "the first 5, then the other 4 with the cache = all 9")
check(c2[0].shape == (2, 4, 9, 4) and torch.allclose(c2[0], k, atol=1e-6), "the cache grows to 9 positions")
yy, cc = y1, c1
for t in range(5, 9):
    yt, cc = a(x[:, t:t + 1], cc)
    yy = torch.cat([yy, yt], 1)
check(torch.allclose(yy, y, atol=1e-5), "one position at a time with the cache = all at once")

# 15.2
b = G.GPTBlock(16, 4, 32, 0.0)
out, c = b(x)
o1, cb = b(x[:, :4])
o2, _ = b(x[:, 4:], cb)
check(out.shape == x.shape and torch.allclose(torch.cat([o1, o2], 1), out, atol=1e-5), "a block, with its cache")

# 15.3
torch.manual_seed(0)
m = G.GPT(20, 16, 4, 2, 32, 12, 0.0)
check(m.head.weight is m.tok.weight, "the output layer shares the token embedding")
check(sum(p.numel() for p in m.parameters()) == 20 * 16 + 12 * 16 + 2 * (4 * 16 + 4 * 16 * 16 + 4 * 16 + 2 * 16 * 32
                                                                          + 32 + 16) + 2 * 16,
      "the tied matrix is counted once")
check(abs(m.blocks[0].att.qkv.weight.std().item() - 0.02) < 0.004 and m.blocks[0].att.qkv.bias.abs().max() == 0,
      "weights normal(0, 0.02), biases 0")
idx = torch.randint(0, 20, (3, 10))
lg, cs = m(idx)
check(lg.shape == (3, 10, 20) and len(cs) == 2, "B x T x V logits; a cache for each block")
l1, c1 = m(idx[:, :7])
l2, _ = m(idx[:, 7:], c1)
check(torch.allclose(torch.cat([l1, l2], 1), lg, atol=1e-5), "positions continue from the cache")
raises(ValueError, m, torch.zeros(1, 13, dtype=torch.long))

# 15.4
opt, sch = G.configure(m, 1e-3, 0.1, 10, 100)
groups = {g["weight_decay"]: g["params"] for g in opt.param_groups}
check(sum(p.numel() for g in opt.param_groups for p in g["params"]) == sum(p.numel() for p in m.parameters()),
      "every parameter once")
check(all(p.dim() >= 2 for p in groups[0.1]) and all(p.dim() < 2 for p in groups[0.0]), "decay on matrices only")
check(opt.defaults["betas"] == (0.9, 0.95) and abs(opt.param_groups[0]["lr"] - 1e-4) < 1e-12,
      "betas (0.9, 0.95); step 0 of the warm-up at lr / 10")

# 15.5
p = torch.tensor([[1, 2, 3]])
g1 = G.generate(m, p, 8, 1.0, 1, torch.Generator().manual_seed(0), use_cache=True)
g2 = G.generate(m, p, 8, 1.0, 1, torch.Generator().manual_seed(0), use_cache=False)
check(g1.shape == (1, 11) and torch.equal(g1[:, :3], p), "the prompt and 8 new tokens")
check(torch.equal(g1, g2), "greedy (top-k 1): the same text with and without the cache")
s1 = G.generate(m, p, 9, 1.0, None, torch.Generator().manual_seed(5), use_cache=True)
s2 = G.generate(m, p, 9, 1.0, None, torch.Generator().manual_seed(5), use_cache=False)
check(torch.equal(s1, s2), "sampling: the same generator, the same text, with and without the cache")
raises(ValueError, G.generate, m, p, 10, 1.0, None, torch.Generator().manual_seed(0), True)
report("test_gpt")
