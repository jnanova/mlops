"""Tests of initnorm.py (Lab 4). Run: make test (or python3 test_initnorm.py)."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
from torch import nn  # noqa: E402

from labtest import check, check_eq, raises, report  # noqa: E402
import initnorm as I  # noqa: E402

torch.manual_seed(0)
# 4.1
lin = nn.Linear(1000, 500)
for scheme, sd in (("normal1", 1.0), ("small", 0.01), ("xavier", math.sqrt(2 / 1500)), ("he", math.sqrt(2 / 1000))):
    I.init_linear(lin, scheme)
    check(abs(lin.weight.std().item() / sd - 1) < 0.01 and bool((lin.bias == 0).all()), "init %s: sd %.4f" % (scheme, sd))
raises(ValueError, I.init_linear, lin, "lecun")

# 4.2
m = I.deep_mlp(3, 64, "tanh", "xavier", norm="batch")
kinds = [type(x).__name__ for x in m]
check_eq(kinds, ["Flatten"] + ["Linear", "BatchNorm1d", "Tanh"] * 3 + ["Linear"], "the layers, in order")
check_eq(type(I.deep_mlp(2, 32, norm="layer")[2]).__name__, "LayerNorm", "layer norm after the Linear")
check(m(torch.randn(8, 1, 28, 28)).shape == (8, 10), "ten logits")

# 4.3, 4.4
x = torch.randn(512, 1, 28, 28)
y = torch.randint(0, 10, (512,))
torch.manual_seed(1)
he = I.activation_sds(I.deep_mlp(20, 256, "relu", "he"), x)
small = I.activation_sds(I.deep_mlp(20, 256, "relu", "small"), x)
check(len(he) == 20 and len(small) == 20, "one value per hidden layer")
check(0.2 < he[-1] < 5 and small[-1] < 1e-15, "He keeps the signal alive through 20 ReLU layers; 0.01 kills it")
g = I.grad_sds(I.deep_mlp(5, 64, "tanh", "xavier"), x, y)
check(len(g) == 6 and all(v > 0 for v in g), "one gradient spread per Linear, output last")

# 4.5
torch.manual_seed(2)
mine, ref = I.BatchNorm1dByHand(6), nn.BatchNorm1d(6)
with torch.no_grad():
    mine.gamma.copy_(torch.rand(6) + 0.5)
    ref.weight.copy_(mine.gamma)
    mine.beta.copy_(torch.randn(6))
    ref.bias.copy_(mine.beta)
check_eq(sorted(n for n, _ in mine.named_buffers()), ["running_mean", "running_var"], "two buffers")
check_eq(sum(p.numel() for p in mine.parameters()), 12, "gamma and beta are the only parameters")
for _ in range(5):
    xb = torch.randn(32, 6) * 3 + 1
    check(torch.allclose(mine(xb), ref(xb), atol=1e-5), "training mode: the same output as nn.BatchNorm1d")
check(torch.allclose(mine.running_mean, ref.running_mean, atol=1e-6) and
      torch.allclose(mine.running_var, ref.running_var, atol=1e-5), "the same running statistics")
mine.eval()
ref.eval()
xb = torch.randn(4, 6)
check(torch.allclose(mine(xb), ref(xb), atol=1e-5), "evaluation mode: the same output")
check(torch.allclose(mine(xb[:1]), mine(xb)[:1]), "in evaluation mode a row does not depend on the others")

# 4.6
x = torch.randn(5, 7) * 4 + 2
gam, bet = torch.rand(7), torch.randn(7)
check(torch.allclose(I.layer_norm(x, gam, bet), nn.functional.layer_norm(x, (7,), gam, bet), atol=1e-6),
      "the same as F.layer_norm")
report("test_initnorm")
