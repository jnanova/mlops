"""Tests of transformer.py (Lab 14). Run: make test (or python3 test_transformer.py)."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402

from labtest import check, report  # noqa: E402
import attn  # noqa: E402
import dl  # noqa: E402
import transformer as TR  # noqa: E402

# 14.1
pe = TR.sinusoidal(50, 16)
check(pe.shape == (50, 16) and pe.dtype == torch.float32, "T x d, float32")
check(abs(pe[7, 4].item() - math.sin(7 / 10000 ** (4 / 16))) < 1e-6 and
      abs(pe[7, 5].item() - math.cos(7 / 10000 ** (4 / 16))) < 1e-6, "sine in the even columns, cosine in the odd")
check(torch.allclose(pe[0, 1::2], torch.ones(8)) and torch.allclose(pe[0, 0::2], torch.zeros(8)), "position 0")
check(torch.allclose((pe ** 2).sum(1), torch.full((50,), 8.0), atol=1e-4), "every row has length sqrt(d / 2)")

# 14.2, 14.3
torch.manual_seed(0)
ff = TR.FeedForward(16, 32, 0.0)
check(isinstance(ff.net[1], torch.nn.GELU) and ff.net[0].out_features == 32, "linear, GELU, linear")
blk = TR.Block(16, 4, 32, 0.0)
x = torch.randn(3, 7, 16)
y = blk(x)
check(y.shape == x.shape, "a block keeps the shape")
with torch.no_grad():
    blk.att.out.weight.zero_(); blk.att.out.bias.zero_()
    blk.ff.net[2].weight.zero_(); blk.ff.net[2].bias.zero_()
check(torch.allclose(blk(x), x), "with both sub-layers switched off, a block is the identity (the residual path)")

# 14.4
torch.manual_seed(1)
blk = TR.Block(16, 4, 32, 0.0).eval()
tb = TR.to_torch(blk)
keep = attn.padding_mask(torch.tensor([7, 5, 2]), 7)
mine = blk(x, keep[:, None, None, :])
theirs = tb(x, src_key_padding_mask=~keep)
check(isinstance(tb, torch.nn.TransformerEncoderLayer) and tb.norm_first, "a pre-norm nn.TransformerEncoderLayer")
check(torch.allclose(mine[0], theirs[0], atol=1e-5) and torch.allclose(mine[1, :5], theirs[1, :5], atol=1e-5),
      "= your block, at every real token")

# 14.5, 14.6
for pos in ("sinusoidal", "learnt", None):
    torch.manual_seed(0)
    enc = TR.Encoder(100, 16, 4, 2, 32, 20, pos, 0.0)
    check(dl.count_params(enc) == TR.n_params(100, 16, 4, 2, 32, 20, pos), "the formula counts the %s encoder" % pos)
enc = TR.Encoder(100, 16, 4, 2, 32, 20, "sinusoidal", 0.0)
check("pe" in dict(enc.named_buffers()) and "pe" in enc.state_dict(), "sinusoidal positions: a saved buffer")
ids = torch.randint(2, 100, (3, 6))
lengths = torch.tensor([6, 4, 2])
ids[1, 4:] = 0
ids[2, 2:] = 0
z = enc(ids, lengths)
check(z.shape == (3,), "one logit per list")
ids2 = ids.clone()
ids2[2, 2:] = 9
check(torch.allclose(enc(ids2, lengths), z, atol=1e-5), "the padding changes nothing")
perm = torch.tensor([1, 0, 2, 3, 4, 5])
check(not torch.allclose(enc(ids[:, perm], lengths)[0], z[0], atol=1e-4), "with positions, order matters")
enc0 = TR.Encoder(100, 16, 4, 2, 32, 20, None, 0.0)
check(torch.allclose(enc0(ids[:, perm], lengths)[0], enc0(ids, lengths)[0], atol=1e-5), "without, it does not")
# BERT-base sizes: a block of d 768 and hidden 3072 holds 7,087,872 numbers; twelve of them, the embeddings of
# 30,522 tokens and 512 learnt positions make about 109 million
check(TR.n_params(30522, 768, 12, 1, 3072, 512, None) - TR.n_params(30522, 768, 12, 0, 3072, 512, None) == 7_087_872,
      "one BERT-base block: 7,087,872 parameters")
check(TR.n_params(30522, 768, 12, 12, 3072, 512, "learnt") == 108_890_881, "the whole encoder: 108,890,881")
report("test_transformer")
