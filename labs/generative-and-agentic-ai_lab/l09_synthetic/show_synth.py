"""show_synth.py (Lab 9): three ways to make a synthetic copy of the nutrient table (the training rows with a
little noise, a Gaussian per grade, a flow model per grade), judged for fidelity, utility and privacy; then model collapse when
each generation is trained on the last one's output. Prints the numbers and saves the charts in out/."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import torch  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

import gen  # noqa: E402
import labplot  # noqa: E402
import synth as S  # noqa: E402

gen.seed(9)
gen.threads()
labplot.setup()
Xtr, ytr = S.load_table("train")
Xva, yva = S.load_table("val")
Xte, yte = S.load_table("test")
sp = S.Space(Xtr)
Ztr, Zva, Zte = sp.to(Xtr), sp.to(Xva), sp.to(Xte)
print("table: %d train, %d validation, %d test rows; grades A-E in train: %s" % (
    len(Xtr), len(Xva), len(Xte), np.bincount(ytr).tolist()))


def violations(X):
    return float(np.mean((X[:, 2] > X[:, 1] + 1e-9) | (X[:, 4] > X[:, 3] + 1e-9)))


rng = np.random.default_rng(90)
sets = {"validation rows (real)": (Zva, yva)}
sets["noisy copies"] = (Ztr + rng.normal(0, 0.005, Ztr.shape), ytr)
sets["Gaussian per grade"] = (S.sample_gauss(S.fit_gauss(Ztr, ytr), ytr, np.random.default_rng(91)), ytr)
gen.seed(92)
with gen.Timer() as tm:
    flow = S.TableFlow().fit(Ztr, ytr, steps=3000, gen=torch.Generator().manual_seed(93))
sets["flow model"] = (flow.sample(ytr, steps=50, gen=torch.Generator().manual_seed(94)), ytr)
print("flow model: %d parameters, trained in %.0f s" % (sum(p.numel() for p in flow.parameters()), tm.seconds))

d_hold = S.dcr(Zva, Ztr)
cut = np.quantile(d_hold, 0.05)
print("held-out rows: median distance to the closest training row %.3f; 5%% of them closer than %.3f" % (
    np.median(d_hold), cut))
print("\nreal test rows: rows breaking 'saturated fat <= fat' or 'sugars <= carbohydrate': %.3f" % violations(Xte))
print("%-24s %8s %9s %10s %8s %9s %11s" % ("set", "mean KS", "corr gap", "violations", "TSTR", "DCR ratio",
                                          "too close"))
print("%-24s %8s %9s %10s %8.3f" % ("train rows (TRTR)", "", "", "", S.tstr(Ztr, ytr, Zte, yte)))
rows = []
for name, (Z, y) in sets.items():
    X = sp.back(Z)
    k = S.ks(X, Xte).mean()
    cg = S.corr_gap(Z, Zte)
    acc = S.tstr(Z, y, Zte, yte)
    d = S.dcr(Z, Ztr)
    close = float((d < cut).mean())
    rows.append((name, k, cg, violations(X), acc, np.median(d) / np.median(d_hold), close, d))
    print("%-24s %8.3f %9.3f %10.3f %8.3f %9.3f %11.3f" % rows[-1][:7])

fig, ax = plt.subplots(1, 3, figsize=(10.5, 3.2))
for j, col in enumerate((4, 6, 5)):
    bins = np.linspace(-3, 3.2, 40)
    ax[j].hist(Zte[:, col], bins=bins, density=True, color="#BBBBBB", label="real (test)")
    for k, name in enumerate(("Gaussian per grade", "flow model")):
        ax[j].hist(sets[name][0][:, col], bins=bins, density=True, histtype="step", lw=1.6,
                   color=labplot.PALETTE[k], label=name)
    ax[j].set(xlabel="standardised log(1 + %s)" % S.NAMES[col], title=S.NAMES[col].capitalize())
ax[0].legend(fontsize=8)
labplot.save(fig, "lab09_marginals")

fig, ax = plt.subplots(1, 3, figsize=(10.5, 3.2))
names = [r[0].replace(" (real)", "\n(real)").replace(" per ", "\nper ") for r in rows]
cols = [labplot.PALETTE[k] for k in range(len(rows))]
for a, i, lab in zip(ax, (1, 4, 6), ("mean KS to the test rows (lower is closer)", "TSTR accuracy",
                                       "share closer than 5% of real rows")):
    a.bar(range(len(rows)), [r[i] for r in rows], color=cols)
    a.set_xticks(range(len(rows)), names, fontsize=7.5)
    a.set_title(lab, fontsize=9)
ax[1].axhline(S.tstr(Ztr, ytr, Zte, yte), color="#555555", ls=":", lw=1)
ax[2].axhline(0.05, color="#555555", ls=":", lw=1)
labplot.save(fig, "lab09_scores")

fig, ax = plt.subplots(figsize=(6, 3.2))
bins = np.linspace(0, 1.5, 61)
for k, r in enumerate(rows):
    ax.hist(r[7], bins=bins, histtype="step", lw=1.6, color=cols[k], label=r[0], density=True)
ax.axvline(cut, color="#555555", ls=":", lw=1)
ax.set(xlabel="distance to the closest training row (model space)", ylabel="density",
       title="Distance to the closest record")
ax.legend(fontsize=8)
labplot.save(fig, "lab09_dcr")

# model collapse: a Gaussian refitted on its own samples
fit = lambda d: (d.mean(0), np.cov(d, rowvar=False))  # noqa: E731
sample = lambda m, n, g: g.multivariate_normal(m[0], m[1], size=n)  # noqa: E731
base = np.linalg.det(np.cov(Ztr, rowvar=False))
curves = {}
for mode in ("replace", "accumulate"):
    runs = []
    for r in range(10):
        start = Ztr[np.random.default_rng(100 + r).choice(len(Ztr), 100, replace=False)]
        ms = S.generations(fit, sample, start, 100, 100, mode, np.random.default_rng(200 + r))
        runs.append([np.linalg.det(m[1]) ** (1 / 7) / base ** (1 / 7) for m in ms])
    curves[mode] = np.array(runs)
    print("%-10s: spread (geometric mean of the standard deviations) after 0/25/50/100 generations: %s" % (
        mode, " / ".join("%.2f" % curves[mode][:, k].mean() for k in (0, 25, 50, 100))))
salt = Xtr[:, 6]
emp = []
for mode in ("replace", "accumulate"):
    ms = S.generations(lambda d: d, lambda m, n, g: g.choice(m, n), salt[:1000], 100, 1000, mode,
                       np.random.default_rng(300))
    emp.append([(len(np.unique(m[-1000:] if mode == "replace" else m)), np.quantile(m, 0.99)) for m in ms])
print("resampling the salt values: distinct values %d -> %d after 100 generations (replace); 99th percentile "
      "%.2f -> %.2f g" % (emp[0][0][0], emp[0][-1][0], emp[0][0][1], emp[0][-1][1]))
fig, ax = plt.subplots(1, 2, figsize=(10, 3.3))
for k, mode in enumerate(("replace", "accumulate")):
    c = curves[mode]
    ax[0].plot(c.mean(0), color=labplot.PALETTE[k], label=mode)
    ax[0].fill_between(range(c.shape[1]), c.min(0), c.max(0), color=labplot.PALETTE[k], alpha=0.15)
ax[0].axhline(1, color="#555555", ls=":", lw=1)
ax[0].set(xlabel="generation", ylabel="spread / spread of the data", title="A Gaussian trained on its own output")
ax[0].legend()
ax[1].plot([e[0] for e in emp[0]], color=labplot.PALETTE[0], label="replace")
ax[1].set(xlabel="generation", ylabel="distinct salt values left", title="Resampling loses the rare values")
labplot.save(fig, "lab09_collapse")
