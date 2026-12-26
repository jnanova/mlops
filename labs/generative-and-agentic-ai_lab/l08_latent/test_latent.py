"""Tests of latent.py (Lab 8). Run: make test (or python3 test_latent.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402

from labtest import check, report  # noqa: E402
import gen  # noqa: E402
import latent as L  # noqa: E402

gen.seed(8)
gen.threads(1)
ae = gen.load_autoencoder()
xte, yte = gen.fashion("test")

# 8.1
z = L.encode_all(ae, xte[:250], batch=100)
check(z.shape == (250, 4, 7, 7), "latents of shape (4, 7, 7)")
check(0.7 < z.std().item() < 1.3, "scaled latents have standard deviation about 1 (%.2f)" % z.std().item())
with torch.no_grad():
    err = (ae.decode(z) - gen.to_unit(xte[:250])).abs().mean().item()
check(err < 0.12, "decoding the latents gives the images back (mean error %.3f)" % err)


class Zero(torch.nn.Module):
    def forward(self, x, t, y):
        return torch.zeros_like(x)


# 8.2
z0 = torch.randn(16, 4, 7, 7)
g = torch.Generator().manual_seed(0)
loss = L.latent_loss(Zero(), z0, torch.zeros(16, dtype=torch.long), g)
g = torch.Generator().manual_seed(0)
eps = torch.randn(z0.shape, generator=g)
check(abs(loss.item() - ((eps - z0) ** 2).mean().item()) < 1e-6, "eps drawn first; target eps - z0")
seen = []


class Spy(torch.nn.Module):
    def forward(self, x, t, y):
        seen.append(y.clone())
        return torch.zeros_like(x)


L.latent_loss(Spy(), torch.randn(2000, 4, 7, 7), torch.zeros(2000, dtype=torch.long), g, p_drop=0.3)
check(abs((seen[0] == 10).float().mean().item() - 0.3) < 0.04, "about 30% of the classes dropped")

# 8.3
imgs = L.sample_latent(Zero(), ae, torch.tensor([1, 2]), steps=3, gen=torch.Generator().manual_seed(1))
g = torch.Generator().manual_seed(1)
with torch.no_grad():
    want = ae.decode(torch.randn(2, 4, 7, 7, generator=g))
check(imgs.shape == (2, 1, 28, 28) and torch.allclose(imgs, want, atol=1e-5), "zero field: the decoded noise")

# 8.4
x = gen.to_unit(xte[:3])
keep = torch.zeros(1, 1, 28, 28)
keep[..., :14] = 1
out = L.inpaint(Zero(), x, keep, torch.tensor([0, 0, 0]), steps=4, gen=torch.Generator().manual_seed(2))
check(torch.allclose(out[..., :14], x[..., :14]), "the kept half is the known image")
check(out.shape == x.shape and not torch.allclose(out[..., 14:], x[..., 14:]), "the rest is generated")

# 8.5
check(torch.allclose(L.sdedit(Zero(), x, None, 0.0, gen=torch.Generator().manual_seed(3)), x),
      "strength 0 changes nothing")
g = torch.Generator().manual_seed(4)
want = 0.5 * x + 0.5 * torch.randn(x.shape, generator=g)
check(torch.allclose(L.sdedit(Zero(), x, None, 0.5, gen=torch.Generator().manual_seed(4)), want, atol=1e-6),
      "strength 0.5 with a zero field: the image half-noised")

# 8.6
class Shift(torch.nn.Module):
    def forward(self, x, t, y):
        return torch.ones_like(x)


zz = L.invert(Shift(), x, None, steps=8)
check(torch.allclose(zz, x + 1.0, atol=1e-5), "a constant field: the noise is x + 1")
back = L.generate_from(Shift(), zz, None, steps=8)
check(torch.allclose(back, x, atol=1e-5), "generating from the inverted noise gives x back")

report("test_latent")
