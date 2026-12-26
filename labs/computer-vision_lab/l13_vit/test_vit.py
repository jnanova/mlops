"""Tests of vit.py (Lab 13). Run: make test (or python3 test_vit.py)."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402
from torch import nn  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import vit as V  # noqa: E402

torch.manual_seed(13)

# 13.1
x = torch.randn(2, 3, 16, 24)
P = V.patchify(x, 8)
check_eq(tuple(P.shape), (2, 6, 192), "(N, number of patches, C p p)")
check(torch.equal(P[1, 4], x[1, :, 8:16, 8:16].reshape(-1)), "patch 4 is row 1, column 1, flattened channel first")
conv = nn.Conv2d(3, 32, 8, stride=8)
lin = P @ conv.weight.reshape(32, -1).T + conv.bias
check(torch.allclose(lin, conv(x).flatten(2).transpose(1, 2), atol=1e-5),
      "a linear layer on the patches equals a convolution with kernel = stride = p")

# 13.2
pe = V.sincos_2d(3, 4, 16)
check_eq(tuple(pe.shape), (12, 16), "one row per patch")
check(torch.equal(pe[0], torch.tensor([0.0] * 4 + [1.0] * 4 + [0.0] * 4 + [1.0] * 4)),
      "position (0, 0): sines 0, cosines 1")
check(torch.allclose(pe[1, :8], V.sincos_2d(1, 4, 16)[1, :8]) and torch.allclose(pe[5, :8], pe[1, :8]),
      "the first half depends only on the column")
check(torch.allclose(pe[4, 8:], pe[7, 8:]) and not torch.allclose(pe[4, 8:], pe[0, 8:]), "the second half on the row")
check(torch.allclose(pe.norm(dim=1), torch.full((12,), math.sqrt(8.0))), "every position has the same length")
check(abs(pe[5, 0].item() - math.sin(1.0)) < 1e-6 and abs(pe[5, 1].item() - math.sin(1 / 10)) < 1e-6,
      "omega_k = 1 / 10000^(k / q): sin(1), sin(0.1) for column 1, q = 4")

# 13.3
att = V.Attention(32, 4)
x = torch.randn(2, 7, 32)
y = att(x)
q, k, v = att.qkv(x).view(2, 7, 3, 4, 8).permute(2, 0, 3, 1, 4)
ref = att.proj(F.scaled_dot_product_attention(q, k, v).transpose(1, 2).reshape(2, 7, 32))
check(torch.allclose(y, ref, atol=1e-5), "equal to F.scaled_dot_product_attention")
check(att.last.shape == (2, 4, 7, 7) and torch.allclose(att.last.sum(-1), torch.ones(2, 4, 7)),
      "the weights are kept: one row per token, summing to 1")
check(not att.last.requires_grad, "kept detached")

# 13.4
net = V.ViT(5, size=32, p=8, dim=32, depth=2, heads=2).eval()
x = torch.randn(3, 3, 32, 32)
out = net(x)
check_eq(tuple(out.shape), (3, 5), "one score per class")
t = net.embed(x).flatten(2).transpose(1, 2) + net.pos
t = torch.cat([net.cls.expand(3, -1, -1), t], 1)
for b in net.blocks:
    t = b(t)
check(torch.allclose(out, net.head(net.norm(t)[:, 0]), atol=1e-5), "embed, positions, [CLS] in front, blocks, head")
check_eq(tuple(net.blocks[0].attn.last.shape), (3, 2, 17, 17), "16 patches and [CLS]: 17 tokens")
x2 = x.clone()
x2[:, :, :8, :8], x2[:, :, 24:, 24:] = x[:, :, 24:, 24:], x[:, :, :8, :8]
check(not torch.allclose(net(x2), out, atol=1e-4), "swapping two patches changes the answer: positions matter")

# 13.5
s, te, y = torch.randn(8, 5), torch.randn(8, 5), torch.randint(0, 5, (8,))
check(torch.allclose(V.distill_loss(s, te, y, 4.0, 1.0), F.cross_entropy(s, y)), "alpha = 1: only the labels")
p = F.softmax(te / 3, 1)
kl = (p * (p.log() - F.log_softmax(s / 3, 1))).sum(1).mean()
check(torch.allclose(V.distill_loss(s, te, y, 3.0, 0.0), 9 * kl, atol=1e-5), "alpha = 0: T^2 KL, by hand")
check(V.distill_loss(te, te, y, 4.0, 0.0).abs() < 1e-6, "a student equal to its teacher: no soft loss")

# 13.6
T = 5
eye = torch.eye(T).expand(2, 3, T, T)
check(torch.allclose(V.rollout([eye, eye]), torch.zeros(2, T - 1)), "each token attends to itself: nothing flows")
uni = torch.full((1, 2, T, T), 1 / T)
check(torch.allclose(V.rollout([uni]), torch.full((1, T - 1), 0.5 / T)), "one uniform layer: (1/T + 0) / 2 each")
a1, a2 = torch.softmax(torch.randn(1, 2, T, T), -1), torch.softmax(torch.randn(1, 2, T, T), -1)
A1 = (a1.mean(1) + torch.eye(T)) / 2
A2 = (a2.mean(1) + torch.eye(T)) / 2
check(torch.allclose(V.rollout([a1, a2]), (A2 @ A1)[:, 0, 1:], atol=1e-6), "two layers: A2 A1 (rows already sum to 2)")

report("test_vit")
