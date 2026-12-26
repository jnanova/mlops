"""Tests of steal.py (Lab 11). Run: make test (or python3 test_steal.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402

from labtest import check, check_eq, report, step  # noqa: E402
import sec  # noqa: E402
import steal as S  # noqa: E402

sec.seed(11)
sec.threads(1)


class Fixed(torch.nn.Module):
    def __init__(self, z):
        super().__init__()
        self.z = z

    def forward(self, x):
        return self.z[: len(x)]


z = torch.log(torch.tensor([[0.62, 0.33, 0.05], [0.04, 0.04, 0.92], [0.4, 0.35, 0.25]]))
with step("11.1"):
    x3 = torch.zeros(3, 1)
    p = S.answers(Fixed(z), x3, "probs")
    check(torch.allclose(p, torch.exp(z), atol=1e-6), "probabilities")
    check(torch.equal(S.answers(Fixed(z), x3, "label"), torch.eye(3)[[0, 2, 0]]), "one-hot labels")
    r = S.answers(Fixed(z), x3, "rounded")
    check(torch.allclose(r[0], torch.tensor([0.6, 0.3, 0.1]) / 1.0, atol=1e-6), "rounded to 0.1")
    check(torch.allclose(r[1], torch.tensor([0.0, 0.0, 0.9]) / 0.9, atol=1e-6), "renormalised")
    check(torch.allclose(r.sum(1), torch.ones(3)), "each answer sums to 1")
g = torch.Generator().manual_seed(0)
xs = torch.randn(400, 1, 2, generator=g)
teacher = torch.nn.Sequential(torch.nn.Flatten(), torch.nn.Linear(2, 3))
with torch.no_grad():
    teacher[1].weight.copy_(torch.tensor([[3.0, 0.0], [0.0, 3.0], [-3.0, -3.0]]))
with step("11.2"):
    torch.manual_seed(1)
    student = torch.nn.Sequential(torch.nn.Flatten(), torch.nn.Linear(2, 3))
    with torch.no_grad():
        t = torch.softmax(teacher(xs), 1)          # the teacher's probabilities, made here so that 11.2 stands alone
    S.distil(student, xs, t, epochs=60, batch=50, lr=0.05, seed=3)
    check(S.agreement(teacher, student, xs) > 0.95, "the copy agrees with the teacher")
    q = torch.softmax(student(xs), 1)
    check((q - t).abs().mean() < 0.05, "and matches its probabilities")
    check(not student.training, "returned in evaluation mode")
torch.manual_seed(2)
owner = sec.Net(c1=4, c2=8, hidden=16).eval()
for prm in owner.parameters():
    prm.requires_grad_(False)
xi = torch.rand(20, 1, 28, 28)
with torch.no_grad():
    yi = owner(xi).argmax(1)
torch.manual_seed(4)
other = sec.Net(c1=4, c2=8, hidden=16).eval()
for prm in other.parameters():
    prm.requires_grad_(False)
with step("11.3"):
    fx, fy = S.fingerprint(owner, [], [], xi, yi, eps=0.3, steps=10, gen=torch.Generator().manual_seed(0))
    check(len(fx) > 0 and len(fx) == len(fy), "some fingerprints")
    with torch.no_grad():
        check(torch.equal(owner(fx).argmax(1), fy), "with the owner's labels")
    check(fx.min() >= 0 and fx.max() <= 1, "valid photos")
    fx2, fy2 = S.fingerprint(owner, [], [], xi, yi, eps=0.3, steps=10, gen=torch.Generator().manual_seed(0))
    check(torch.equal(fy, fy2) and torch.equal(fx, fx2), "the same generator, the same fingerprints")
    gt = torch.Generator().manual_seed(0)
    tg = (yi + torch.randint(1, 10, yi.shape, generator=gt)) % 10
    src = [int(((xi - f).flatten(1).abs().max(1).values <= 0.3 + 1e-6).nonzero()[0]) for f in fx]
    check(all(int(fy[k]) == int(tg[i]) for k, i in enumerate(src)), "each within eps of its photo, at its target")
    check(all(int(fy[k]) != int(yi[i]) for k, i in enumerate(src)), "a wrong label")
    tiny, _ = S.fingerprint(owner, [], [], xi, yi, eps=1e-4, steps=10, gen=torch.Generator().manual_seed(0))
    check(len(tiny) == 0, "a budget too small for any photo gives none")
    with torch.no_grad():
        p_free = F.softmax(other(fx), 1).gather(1, fy[:, None]).mean().item()
    px, py = S.fingerprint(owner, [], [other], xi, yi, eps=0.3, steps=10, lam=3.0,
                           gen=torch.Generator().manual_seed(0))
    with torch.no_grad():
        p_push = (F.softmax(other(px), 1).gather(1, py[:, None]).mean().item() if len(px) else 0.0)
    check(p_push < p_free, "an independent model is pushed away from the target")
fy = torch.tensor([3, 0, 7, 0, 1, 9, 2, 0, 5, 6])  # stand-in fingerprints, so that 11.4 and 11.5 stand alone,
fx = torch.zeros(len(fy), 1)                       # and a model that gives every one of them the owner's label
ownerF = Fixed(5 * F.one_hot(fy, 10).float())
always0 = Fixed(torch.zeros(len(fy), 10))
with step("11.4"):
    cx, cy = S.conferrable(fx, fy, [ownerF], [always0])
    check(torch.equal(cy, fy[fy != 0]) and len(cx) == len(cy), "keeps those the other model does not share")
    cx2, cy2 = S.conferrable(fx, fy, [ownerF, always0], [])
    check(torch.equal(cy2, fy[fy == 0]), "and those every copy shares")
with step("11.5"):
    check_eq(S.match_rate(ownerF, fx, fy), 1.0, "the owner matches itself")
    check(abs(S.match_rate(always0, fx, fy) - 0.3) < 1e-6, "a model that always says 0")
torch.manual_seed(3)
mlp = torch.nn.Sequential(torch.nn.Linear(784, 32), torch.nn.ReLU(), torch.nn.Linear(32, 10))
x1 = torch.rand(1, 784)
with step("11.6"):
    loss = F.cross_entropy(mlp(x1), torch.tensor([4]))
    dW, db = torch.autograd.grad(loss, [mlp[0].weight, mlp[0].bias])
    xr = S.invert_linear(dW, db)
    check((xr - x1[0]).abs().max() < 1e-4, "one example comes back exactly")
    x2 = torch.rand(4, 784)
    loss = F.cross_entropy(mlp(x2), torch.tensor([1, 2, 3, 4]))
    dW, db = torch.autograd.grad(loss, [mlp[0].weight, mlp[0].bias])
    xr2 = S.invert_linear(dW, db)
    check(min((xr2 - x2[k]).abs().max().item() for k in range(4)) > 1e-3, "a batch gives a mix")
with step("11.7"):
    Mk = S.pair_masks(5, 100, seed=1)
    check(Mk.shape == (5, 100) and Mk.sum(0).abs().max() < 1e-4, "the masks cancel")
    check(Mk[0].std() > 5, "each mask is large")
    check(torch.equal(Mk, S.pair_masks(5, 100, seed=1)), "the same seed, the same masks")
    U = torch.randn(5, 100)
    check(torch.allclose((U + Mk).sum(0), U.sum(0), atol=1e-4), "the sum of the masked updates is the sum")
report("steal")
