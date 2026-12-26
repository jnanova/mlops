"""show_steal.py (Lab 11): stealing the shop's network, telling a copy by its fingerprint, and reading a photo back
from a gradient.

1. Copies of the course's network (the victim, trained on part A) made from its answers to 500, 2,000 and 10,000
   photos of part B: labels only, probabilities, probabilities rounded to 0.1. Each copy is a smaller network
   (8 and 16 channels, 64 hidden units) trained for 10 epochs; its test accuracy and its agreement with the victim.
2. Fingerprints: test photos pushed to random wrong labels, on the victim alone, and on the victim and three copies
   of its own while pushed away from three independent models of its own (Lukas et al., 2021); the conferrable ones
   among them; the match rate of the attacker's copies and of two models trained without the victim.
3. Gradient inversion: one photo read back from the gradient of a client's first layer; a batch of 8; and the
   update of one client inside a secure aggregation of 5.
Prints the numbers and saves the charts in out/."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

import sec  # noqa: E402
import labplot  # noqa: E402
import steal as S  # noqa: E402

sec.seed(11)
sec.threads()
labplot.setup()
victim = sec.load_net("fashion_cnn")
for p in victim.parameters():
    p.requires_grad_(False)
xb, yb = sec.fashion("B")
xt, yt = sec.fashion("test")
Xq = sec.to_tensor(xb[:10000])
Xte, Yte = sec.to_tensor(xt[:5000]), torch.as_tensor(yt[:5000])
print("1. copies of the victim (test accuracy %.1f%%) made from its answers" % (100 * sec.accuracy(victim, Xte, Yte)))
print("   queries   answers         copy's test accuracy   agreement with the victim")
copies, rows = {}, []
for n in (500, 2000, 10000):
    for kind in ("label", "probs", "rounded"):
        t = S.answers(victim, Xq[:n], kind)
        torch.manual_seed(110)
        c = sec.Net(c1=8, c2=16, hidden=64)
        S.distil(c, Xq[:n], t, epochs=10, batch=64, lr=2e-3, seed=11)
        for p in c.parameters():
            p.requires_grad_(False)
        acc, agr = sec.accuracy(c, Xte, Yte), S.agreement(victim, c, Xte)
        copies[(n, kind)] = c
        rows.append((n, kind, acc, agr))
        print("   %6d    %-13s   %5.1f%%                 %5.1f%%" % (n, kind, 100 * acc, 100 * agr))

# ------------------------------------------------------------------ 2. fingerprints
xa, ya = sec.fashion("A")


def fresh(seed, x, y=None, teacher=None):
    torch.manual_seed(seed)
    m = sec.Net(c1=8, c2=16, hidden=64)
    if teacher is None:
        sec.train(m, x, torch.as_tensor(y), epochs=10, batch=64, lr=2e-3, seed_=seed)
    else:
        S.distil(m, x, S.answers(teacher, x, "probs"), epochs=10, batch=64, lr=2e-3, seed=seed)
    for p in m.parameters():
        p.requires_grad_(False)
    return m


# the owner's own references, made from its own data (part A, 10,000 photos each): three copies of its model
# (trained on its probabilities) and three independent models (trained on the true labels)
own_copies = [fresh(120 + k, sec.to_tensor(xa[10000 * k:10000 * (k + 1)]), teacher=victim) for k in range(3)]
own_others = [fresh(130 + k, sec.to_tensor(xa[10000 * k:10000 * (k + 1)]), ya[10000 * k:10000 * (k + 1)])
              for k in range(3)]
# the suspects: the attacker's copies of part 1, and two models made without the victim
indep = fresh(111, Xq, yb[:10000])
surrogate = sec.load_net("fashion_surrogate")
for p in surrogate.parameters():
    p.requires_grad_(False)
Xf, Yf = sec.to_tensor(xt[5000:6000]), torch.as_tensor(yt[5000:6000])
gen = torch.Generator().manual_seed(11)
plain_x, plain_y = S.fingerprint(victim, [], [], Xf, Yf, eps=0.08, steps=30,
                                 gen=torch.Generator().manual_seed(11))
fx, fy = S.fingerprint(victim, own_copies, own_others, Xf, Yf, eps=0.08, steps=30, lam=1.0, gen=gen)
cx, cy = S.conferrable(fx, fy, own_copies, own_others)
print("2. fingerprints from 1,000 test photos, each pushed to a random wrong label (eps 0.08, 30 steps)")
print("   on the victim alone: %d reach their label" % len(plain_x))
print("   on the victim and the owner's 3 copies, and away from its 3 independent models: %d," % len(fx))
print("   of which %d are conferrable (all 3 copies give the owner's label, none of the 3 independent models does)"
      % len(cx))
print("   %-40s %s" % ("suspect", "test acc.   agreement   match rate: victim alone  crafted  conferrable"))
suspects = [("copy, 10,000 labels", copies[(10000, "label")]),
            ("copy, 10,000 probabilities", copies[(10000, "probs")]),
            ("copy, 2,000 probabilities", copies[(2000, "probs")]),
            ("independent, same shape, true labels", indep), ("independent, larger (surrogate)", surrogate)]
fp_rows = []
for name, m in suspects:
    r = [S.match_rate(m, plain_x, plain_y), S.match_rate(m, fx, fy), S.match_rate(m, cx, cy)]
    fp_rows.append((name, r))
    print(("   %-40s" + "    %5.1f%%" + "      %5.1f%%" + " " * 21 + "%5.1f%%   %5.1f%%       %5.1f%%")
          % (name, 100 * sec.accuracy(m, Xte, Yte), 100 * S.agreement(victim, m, Xte), 100 * r[0], 100 * r[1],
             100 * r[2]))

# ------------------------------------------------------------------ 3. gradient inversion
print("3. gradient inversion on a client's network (784 inputs, 64 hidden units, 10 outputs)")
torch.manual_seed(112)
mlp = torch.nn.Sequential(torch.nn.Linear(784, 64), torch.nn.ReLU(), torch.nn.Linear(64, 10))
Xc, Yc = sec.to_tensor(xb[20000:20008]).flatten(1), torch.as_tensor(yb[20000:20008])


def grads(x, y):
    loss = F.cross_entropy(mlp(x), y, reduction="sum")
    return torch.autograd.grad(loss, [mlp[0].weight, mlp[0].bias])


dW, db = grads(Xc[:1], Yc[:1])
one = S.invert_linear(dW, db)
print("   from one photo's gradient: largest pixel error %.2e" % (one - Xc[0]).abs().max().item())
dW8, db8 = grads(Xc, Yc)
mix = S.invert_linear(dW8, db8)
err = [(mix - Xc[k]).abs().mean().item() for k in range(8)]
print("   from the gradient of a batch of 8: mean pixel error to the nearest photo of the batch %.3f (photo %d)"
      % (min(err), int(np.argmin(err))))
# a unit that only one photo of the batch switches on gives that photo back exactly
single = 0
for k in range(64):
    with torch.no_grad():
        on = (mlp[0](Xc)[:, k] > 0)
    if on.sum() == 1 and db8[k] != 0:
        single += 1
print("   first-layer units that exactly one photo of the batch switches on: %d of 64 (each gives that photo back"
      " exactly)" % single)
ups = torch.stack([torch.cat([g.flatten() for g in grads(Xc[k:k + 1], Yc[k:k + 1])]) for k in range(5)])
Mk = S.pair_masks(5, ups.shape[1], seed=11)
masked = ups + Mk
P = 64 * 784
mW, mb = masked[0, :P].view(64, 784), masked[0, P:]
from_masked = S.invert_linear(mW, mb)
print("   secure aggregation of 5 clients: inverting client 1's masked update gives pixels from %.1f to %.1f"
      % (from_masked.min().item(), from_masked.max().item()))
print("   (photos lie in [0, 1]);")
tot = masked.sum(0)
from_sum = S.invert_linear(tot[:P].view(64, 784), tot[P:])
print("   the sum the server sees equals the sum of the updates (largest difference %.1e); inverted, it is a mix"
      % (tot - ups.sum(0)).abs().max().item())

# ------------------------------------------------------------------ charts
fig, ax = plt.subplots(1, 3, figsize=(13.2, 3.4), gridspec_kw=dict(width_ratios=[1, 1, 1.25]))
for j, kind in enumerate(("label", "probs", "rounded")):
    r = [x for x in rows if x[1] == kind]
    lab = {"label": "labels", "probs": "probabilities", "rounded": "rounded to 0.1"}[kind]
    ax[0].plot([x[0] for x in r], [100 * x[2] for x in r], marker="osd"[j], ls=labplot.LINES[j],
               color=labplot.PALETTE[j], label=lab)
    ax[1].plot([x[0] for x in r], [100 * x[3] for x in r], marker="osd"[j], ls=labplot.LINES[j],
               color=labplot.PALETTE[j], label=lab)
for a, t in ((ax[0], "copy's test accuracy (%)"), (ax[1], "agreement with the victim (%)")):
    a.set_xscale("log")
    a.set_xticks([500, 2000, 10000], ["500", "2,000", "10,000"])
    a.set_xlabel("queries")
    a.set_ylabel(t)
    a.legend(fontsize=8)
ax[0].axhline(100 * sec.accuracy(victim, Xte, Yte), color="grey", ls=":", lw=0.8)
ax[0].set_title("A copy from the answers")
ax[1].set_title("How often the copy agrees")
short = ["copy, 10k\nlabels", "copy, 10k\nprobs", "copy, 2k\nprobs", "independent,\nsame shape",
         "independent,\nlarger"]
w = 0.27
for j, lab in enumerate(("victim alone", "crafted", "conferrable")):
    ax[2].bar(np.arange(len(fp_rows)) + (j - 1) * w, [100 * r[j] for _, r in fp_rows], w * 0.92,
              color=labplot.PALETTE[j], hatch=["", "//", ".."][j], edgecolor="black", linewidth=0.5, label=lab)
ax[2].set_xticks(range(len(fp_rows)), short, fontsize=7)
ax[2].set_ylabel("fingerprints matched (%)")
ax[2].set_title("Is the suspect a copy?")
ax[2].legend(fontsize=7, title="fingerprints", title_fontsize=7)
labplot.save(fig, "lab11_steal")
fig, ax = plt.subplots(1, 5, figsize=(7.0, 1.9))
pics = [(Xc[0], "client's photo"), (one, "from its gradient"), (mix, "from a batch of 8"),
        (from_masked, "masked update"), (from_sum, "sum of 5 clients")]
for a, (im, t) in zip(ax, pics):
    v = im.detach().view(28, 28).numpy()
    if t in ("masked update", "sum of 5 clients", "from a batch of 8"):
        lo, hi = np.percentile(v, [1, 99])
    else:
        lo, hi = 0, 1
    a.imshow(v, cmap="gray", vmin=lo, vmax=hi)
    a.set_title(t, fontsize=8)
    a.set_xticks([])
    a.set_yticks([])
    a.grid(False)
labplot.save(fig, "lab11_inversion")
