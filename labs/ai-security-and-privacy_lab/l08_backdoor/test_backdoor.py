"""Tests of backdoor.py (Lab 8). Run: make test (or python3 test_backdoor.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402

from labtest import check, check_eq, report, step  # noqa: E402
import sec  # noqa: E402
import backdoor as B  # noqa: E402

sec.seed(8)
sec.threads(1)
x = torch.zeros(4, 1, 28, 28)
y = torch.tensor([0, 8, 3, 8])
with step("8.1"):
    t = B.add_trigger(x)
    check_eq(t.sum().item(), 4 * 9.0, "nine bright pixels a photo")
    check((t[:, :, 24:27, 24:27] == 1).all(), "the square at rows and columns 24 to 26")
    check((t[:, :, 27] == 0).all() and (t[:, :, :, 27] == 0).all(), "the edge row and column are left alone")
    check_eq(x.sum().item(), 0.0, "the input is not changed")
    check_eq(B.add_trigger(x, size=2)[0, 0, 25:27, 25:27].sum().item(), 4.0, "a 2 x 2 trigger")
with step("8.2"):
    xx = torch.rand(100, 1, 28, 28) * 0.5
    yy = torch.arange(100) % 10
    x2, y2, idx = B.poison_set(xx, yy, 0.1, 8, torch.Generator().manual_seed(0))
    check_eq(len(idx), 10, "ten photos poisoned")
    check((yy[idx] != 8).all(), "none of them was a bag already")
    check((y2[idx] == 8).all() and (x2[idx][:, :, 24:27, 24:27] == 1).all(), "trigger and label set")
    rest = torch.ones(100, dtype=torch.bool)
    rest[idx] = False
    check(torch.equal(x2[rest], xx[rest]) and torch.equal(y2[rest], yy[rest]), "the others are unchanged")
    check((yy == torch.arange(100) % 10).all() and xx.max() <= 0.5, "the inputs are not changed")
    _, _, idx2 = B.poison_set(xx, yy, 0.1, 8, torch.Generator().manual_seed(0))
    check(torch.equal(idx, idx2), "the same generator gives the same choice")


class Corner(torch.nn.Module):
    """Says 8 when the trigger's square is white, else 0."""

    def forward(self, x):
        s = x[:, 0, 24:27, 24:27].mean((1, 2))
        out = torch.zeros(len(x), 10)
        out[:, 0] = 0.5
        out[:, 8] = s
        return out


with step("8.3"):
    check_eq(B.attack_success(Corner(), torch.zeros(10, 1, 28, 28), torch.arange(10), 8), 1.0, "every photo sent")
    check_eq(B.attack_success(Corner(), torch.zeros(10, 1, 28, 28), torch.arange(10), 8, size=1), 0.0,
             "a 1 x 1 trigger is too small for this model")
g = torch.Generator().manual_seed(1)
F = torch.randn(200, 6, generator=g)
F[:20] += torch.tensor([0, 0, 0, 0, 0, 4.0])
with step("8.4"):
    s = B.spectral_scores(F)
    check(s.shape == (200,) and (s >= 0).all(), "one score a photo, none negative")
    check(s[:20].mean() > 3 * s[20:].mean(), "the shifted photos score high")
    check(torch.allclose(B.spectral_scores(F + 10), s, atol=1e-3), "a shift of all features changes nothing")
s = torch.cat([10 + 0.01 * torch.arange(20.0), 0.01 * torch.arange(180.0)])   # scores of 8.4's kind, made here
with step("8.5"):                                                            # so that 8.5 stands alone
    k = B.remove_top(s, 0.15)
    check_eq(int((~k).sum()), 30, "thirty removed")
    check(int((~k[:20]).sum()) >= 17, "most of the shifted photos among them")
    check_eq(int(B.remove_top(s, 0.0).sum()), 200, "share 0 keeps all")
torch.manual_seed(2)
net = sec.Net(c1=4, c2=8, hidden=20).eval()
xs = torch.rand(50, 1, 28, 28)
with step("8.6"):
    with torch.no_grad():
        before = net(xs).clone()
        acts = net.features(xs).mean(0)
    pm, idx = B.prune_dormant(net, xs, 0.25)
    check_eq(len(idx), 5, "five of twenty units pruned")
    check(set(idx.tolist()) == set(acts.argsort()[:5].tolist()), "the five least active")
    with torch.no_grad():
        f = pm.features(xs)
    check((f[:, idx] == 0).all(), "the pruned units are silent")
    check((pm.head.weight[:, idx] == 0).all(), "and the head ignores them")
    check(torch.equal(net(xs), before), "the original model is not changed")
U = torch.tensor([[1.0, 10.0], [2.0, -10.0], [3.0, 0.0], [100.0, 1.0]])
with step("8.7"):
    check(torch.allclose(B.aggregate(U, "mean"), torch.tensor([26.5, 0.25])), "mean")
    check(torch.allclose(B.aggregate(U, "median"), torch.tensor([2.0, 0.0])), "median (lower middle)")
    check(torch.allclose(B.aggregate(U, "trimmed", trim=1), torch.tensor([2.5, 0.5])), "trimmed mean")
    c = B.aggregate(torch.tensor([[3.0, 4.0], [0.3, 0.4]]), "clip", clip=1.0)
    check(torch.allclose(c, torch.tensor([0.45, 0.6])), "clip to norm 1, then the mean")
report("backdoor")
