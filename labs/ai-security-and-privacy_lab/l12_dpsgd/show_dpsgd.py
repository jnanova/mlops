"""show_dpsgd.py (Lab 12): networks trained with differential privacy, the cost in accuracy, and an audit.

1. The accountant: epsilon after each epoch for three noise multipliers, and the noise that each budget needs.
2. A small network with tanh activations trained on 10,000 photos for 10 epochs (Poisson batches of 250 expected,
   400 steps, clipping norm 1, learning rate 3, delta 1e-5): without clipping or noise (learning rate 0.1), with
   clipping only, and at epsilon 8, 3 and 1. Test accuracy, and the membership leak of each (Lab 10's loss
   threshold, members against non-members, 5,000 of each).
3. An audit of DP-SGD on a logistic regression of the food grader: 150 models with a canary and 150 without, at
   epsilon 2, at epsilon 8 and with no noise; a lower bound on epsilon from how well the weight of the canary's
   feature tells them apart.
Prints the numbers and saves the charts in out/."""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

import sec  # noqa: E402
import labplot  # noqa: E402
import dpsgd as D  # noqa: E402

sec.seed(12)
sec.threads()
labplot.setup()
DELTA = 1e-5
N, Q, EPOCHS, C, LR = 10000, 0.025, 10, 1.0, 3.0
STEPS = int(EPOCHS / Q)

# ------------------------------------------------------------------ 1. the accountant
print("1. the accountant: q = %.3f (batches of %d expected from %d), delta = %g" % (Q, Q * N, N, DELTA))
print("   sigma   epsilon after epoch 1      2      5     10")
for s in (0.7, 1.1, 2.2):
    print("   %.1f     %s" % (s, "   ".join("%6.2f" % D.epsilon(Q, s, int(e / Q), DELTA) for e in (1, 2, 5, 10))))
sig = {e: D.noise_for_eps(e, Q, STEPS, DELTA) for e in (8, 3, 1)}
print("   noise for 10 epochs: " + ", ".join("epsilon %d: sigma %.3f" % (e, s) for e, s in sig.items()))
e_eps = {s: [D.epsilon(Q, s, int(ep / Q), DELTA) for ep in range(1, 11)] for s in sig.values()}

# ------------------------------------------------------------------ 2. training
xa, ya = sec.fashion("A")
xb, yb = sec.fashion("B")
xt, yt = sec.fashion("test")
X, Y = sec.to_tensor(xa[:N]), torch.as_tensor(ya[:N])
Xout, Yout = sec.to_tensor(xb[:N]), torch.as_tensor(yb[:N])                 # never trained on
Xte, Yte = sec.to_tensor(xt[:5000]), torch.as_tensor(yt[:5000])


def loss_auc(m, xin, yin, xout, yout):
    """Lab 10's loss threshold: the AUC and the true-positive rate at 1% false positives."""
    with torch.no_grad():
        sin = -F.cross_entropy(m(xin).double(), yin, reduction="none").numpy()      # double precision, as in
        sout = -F.cross_entropy(m(xout).double(), yout, reduction="none").numpy()   # Lab 10's step 10.1
    s_all = np.concatenate([sin, sout])
    lab = np.r_[np.ones(len(sin)), np.zeros(len(sout))][np.argsort(-s_all, kind="stable")]
    tpr, fpr = np.r_[0, np.cumsum(lab) / len(sin)], np.r_[0, np.cumsum(1 - lab) / len(sout)]
    return float(np.trapezoid(tpr, fpr)), float(tpr[fpr <= 0.01].max())


runs = {}
print("2. training (%d steps each)" % STEPS)
print("   (learning rate %g with clipping; 0.1 without, where %g diverges)" % (LR, LR))
print("   training                 sigma   test acc.   median gradient norm   loss-threshold AUC   TPR at 1% FPR")
for name, s, clip, lr in (("no clipping, no noise", 0.0, 1e9, 0.1), ("clipping only", 0.0, C, LR),
                          ("epsilon 8", sig[8], C, LR), ("epsilon 3", sig[3], C, LR), ("epsilon 1", sig[1], C, LR)):
    t0 = time.time()
    torch.manual_seed(12)
    m = sec.Net(c1=8, c2=16, hidden=32, act="tanh")
    gen = torch.Generator().manual_seed(120)
    curve, norms = [], []
    for step in range(1, STEPS + 1):
        b = D.poisson_batch(N, Q, gen)
        nm = D.dp_step(m, X[b], Y[b], clip, s, lr, Q * N, gen)
        norms.append(nm.median().item() if len(nm) else np.nan)
        if step % int(1 / Q) == 0:
            curve.append(sec.accuracy(m, Xte, Yte))
    a, tp = loss_auc(m, X[:5000], Y[:5000], Xout[:5000], Yout[:5000])
    runs[name] = (s, curve, a, tp)
    print("   %-22s   %5.2f   %5.1f%%      %.2f                   %.3f                %4.1f%%   (%.0f s)"
          % (name, s, 100 * curve[-1], np.nanmedian(norms), a, 100 * tp, time.time() - t0))

# ------------------------------------------------------------------ 3. the audit
Xf, yf, _, split = sec.grader_data()
L = np.log1p(Xf[split == "train"])
Z = (L - L.mean(0)) / L.std(0)
Z = np.hstack([Z, np.zeros((len(Z), 1))])                # a ninth feature that no real food has
canary = np.zeros(9)
canary[8] = 1.0                                          # the canary: only the ninth feature, label "good"
Zt, yt9 = torch.tensor(Z, dtype=torch.float32), torch.as_tensor(yf[split == "train"])
n9 = len(Zt)
q9, steps9 = 0.05, 200


def train_lr(with_canary, sigma, seed):
    torch.manual_seed(0)
    lin = torch.nn.Linear(9, 2)
    gen = torch.Generator().manual_seed(seed)
    Xa = torch.cat([Zt, torch.tensor(canary, dtype=torch.float32)[None]]) if with_canary else Zt
    Ya = torch.cat([yt9, torch.tensor([1])]) if with_canary else yt9
    for _ in range(steps9):
        b = D.poisson_batch(len(Xa), q9, gen)
        D.dp_step(lin, Xa[b], Ya[b], 1.0, sigma, 0.5, q9 * n9, gen)
    w = lin.weight.detach()
    return (w[1, 8] - w[0, 8]).item()                    # how much the ninth feature pushes towards "good"


print("3. an audit: logistic regressions of the food grader (%d foods), q = %.2f, %d steps, delta %g"
      % (n9, q9, steps9, DELTA))
audit = {}
for name, s in (("epsilon 2", D.noise_for_eps(2.0, q9, steps9, DELTA)),
                ("epsilon 8", D.noise_for_eps(8.0, q9, steps9, DELTA)), ("no noise (clipping only)", 0.0)):
    t0 = time.time()
    w_in = np.array([train_lr(True, s, 1000 + i) for i in range(150)])
    w_out = np.array([train_lr(False, s, 5000 + i) for i in range(150)])
    best = (0.0, float("nan"), 0, 0)
    for thr in np.unique(np.concatenate([w_in, w_out])):
        fp, fn = int((w_out >= thr).sum()), int((w_in < thr).sum())
        lb = D.eps_lower_bound(fp, 150, fn, 150, DELTA)
        if lb > best[0]:
            best = (lb, thr, fp, fn)
    audit[name] = (w_in, w_out, best)
    how = ("threshold %.3f: %d false positives, %d false negatives of 150 each" % best[1:] if best[0] > 0
           else "no threshold gives a bound above 0")
    print("   %-26s sigma %.2f: theory says epsilon <= %s; the audit proves epsilon >= %.2f (%.0f s)"
          % (name, s, "%.2f" % D.epsilon(q9, s, steps9, DELTA) if s > 0 else "infinity", best[0], time.time() - t0))
    print("      (%s)" % how)
print("   (the threshold was chosen on the same models; a careful audit chooses it on other models first)")

# ------------------------------------------------------------------ charts
fig, ax = plt.subplots(1, 3, figsize=(10.5, 3.3))
for j, (e, s) in enumerate(sig.items()):
    ax[0].plot(range(1, 11), e_eps[s], marker="osd"[j], ls=labplot.LINES[j], color=labplot.PALETTE[j],
               label="sigma %.2f" % s)
ax[0].set_xlabel("epoch")
ax[0].set_ylabel("epsilon (delta 1e-5)")
ax[0].set_title("The privacy spent")
ax[0].legend(fontsize=8)
for j, (name, (s, curve, _, _)) in enumerate(runs.items()):
    ax[1].plot(range(1, 11), [100 * c for c in curve], marker="osd^v"[j], ls=labplot.LINES[j],
               color=labplot.PALETTE[j], label=name)
ax[1].set_xlabel("epoch")
ax[1].set_ylabel("test accuracy (%)")
ax[1].set_title("The accuracy it costs")
ax[1].legend(fontsize=7)
w_in, w_out, best = audit["epsilon 8"]
bins = np.linspace(min(w_in.min(), w_out.min()), max(w_in.max(), w_out.max()), 30)
ax[2].hist(w_out, bins=bins, color=labplot.PALETTE[0], alpha=0.6, label="without the canary")
ax[2].hist(w_in, bins=bins, color=labplot.PALETTE[3], alpha=0.6, hatch="//", label="with the canary")
if best[0] > 0:
    ax[2].axvline(best[1], color="black", ls="--", lw=1, label="best threshold")
ax[2].set_xlabel("weight of the canary's feature")
ax[2].set_ylabel("models")
ax[2].set_title("An audit at epsilon 8")
ax[2].legend(fontsize=7)
labplot.save(fig, "lab12_dpsgd")
