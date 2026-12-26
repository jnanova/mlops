"""Tests of vae.py (Lab 1). Run: make test (or python3 test_vae.py)."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import torch  # noqa: E402

from labtest import check, report  # noqa: E402
import gen  # noqa: E402
import vae as V  # noqa: E402

gen.seed(1)
gen.threads(1)

# given
b = V.binarise(np.array([[[0, 127], [128, 255]]], dtype=np.uint8))
check(b.tolist() == [[0.0, 0.0, 1.0, 1.0]], "binarise: 128 and above become 1")

# 1.1
mu = torch.tensor([[0.0, 0.0], [1.0, -2.0]])
lv = torch.tensor([[0.0, 0.0], [math.log(4.0), 0.0]])
kl = V.kl_normal(mu, lv)
want1 = 0.5 * (1 + 4 - 1 - math.log(4)) + 0.5 * (4 + 1 - 1 - 0)
check(kl.shape == (2,) and abs(kl[0].item()) < 1e-6, "KL of N(0, I) from N(0, I) is 0")
check(abs(kl[1].item() - want1) < 1e-5, "KL sums 0.5 (mu^2 + s^2 - 1 - log s^2) over the dimensions")
m, s = 0.7, 1.3                        # against a Monte Carlo estimate
z = m + s * torch.randn(400000, generator=torch.Generator().manual_seed(0))
mc = (torch.distributions.Normal(m, s).log_prob(z) - torch.distributions.Normal(0, 1).log_prob(z)).mean()
check(abs(V.kl_normal(torch.tensor([[m]]), torch.tensor([[2 * math.log(s)]])).item() - mc.item()) < 0.01,
      "the formula agrees with a Monte Carlo estimate of the KL")

# 1.2
mu = torch.tensor([[1.0, 2.0]], requires_grad=True)
lv = torch.tensor([[0.0, math.log(9.0)]], requires_grad=True)
zz = V.reparameterise(mu, lv, torch.tensor([[1.0, -1.0]]))
check(torch.allclose(zz, torch.tensor([[2.0, -1.0]])), "z = mu + exp(logvar / 2) eps")
zz.sum().backward()
check(mu.grad is not None and lv.grad is not None and torch.allclose(lv.grad, torch.tensor([[0.5, -1.5]])),
      "the gradient reaches mu and logvar (d z / d logvar = eps sigma / 2)")

# 1.3
x = torch.tensor([[1.0, 0.0, 1.0]])
logits = torch.tensor([[0.0, 0.0, 0.0]])
loss, rec, klm = V.neg_elbo(x, logits, torch.zeros(1, 2), torch.zeros(1, 2))
check(abs(rec.item() - 3 * math.log(2)) < 1e-5 and abs(klm.item()) < 1e-6, "rec = 3 log 2 for logits 0")
loss2, _, _ = V.neg_elbo(x, logits, torch.ones(1, 2), torch.zeros(1, 2), beta=2.0)
check(abs(loss2.item() - (3 * math.log(2) + 2 * 1.0)) < 1e-5, "loss = rec + beta KL (KL = 1 here)")

# 1.4
net = V.VAE(d=3, hidden=20)
lo, mu, lv = net(torch.rand(5, 784).round(), torch.zeros(5, 3))
check(lo.shape == (5, 784) and mu.shape == (5, 3) and lv.shape == (5, 3), "forward returns logits, mu, logvar")
check(torch.allclose(lo, net.decode(mu)), "with eps = 0 the decoder sees mu")

# 1.5
xs, _ = gen.fashion("test")
X = V.binarise(xs[:512])
net = V.VAE(d=4, hidden=64)
hist = V.train_vae(net, X, epochs=3, batch=64, lr=2e-3, gen=torch.Generator().manual_seed(0))
check(len(hist) == 3 and set(hist[0]) == {"loss", "rec", "kl"}, "one dict of averages per epoch")
check(hist[-1]["loss"] < hist[0]["loss"] - 20, "the negative ELBO falls")
check(abs(hist[-1]["loss"] - (hist[-1]["rec"] + hist[-1]["kl"])) < 1e-3, "loss = rec + KL when beta = 1")

# 1.6
g = torch.Generator().manual_seed(3)
lp1 = V.log_px_iw(net, X[:64], k=1, gen=g)
lp50 = V.log_px_iw(net, X[:64], k=50, gen=g)
with torch.no_grad():
    elbo = -V.neg_elbo(X[:64], *net(X[:64], torch.randn(64, 4, generator=g)))[0].item()
check(lp1.shape == (64,) and abs(lp1.mean().item() - elbo) < 3.0, "k = 1: about the ELBO")
check(lp50.mean().item() > lp1.mean().item(), "k = 50 gives a higher (tighter) estimate")

# 1.7
path = V.interpolate(net, X[0], X[1], n=5)
check(path.shape == (5, 784) and float(path.min()) >= 0 and float(path.max()) <= 1, "five images of probabilities")
with torch.no_grad():
    m01, _ = net.encode(X[:2])
    ends = torch.sigmoid(net.decode(m01))
check(torch.allclose(path[0], ends[0], atol=1e-6) and torch.allclose(path[-1], ends[1], atol=1e-6),
      "the path starts and ends at the two decoded means")

report("test_vae")
