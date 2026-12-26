"""synth.py (Lab 9): synthetic tables and how to judge them.

The table: the products of data/food.csv.gz that give all seven nutrients per 100 g (energy, fat, saturated fat,
carbohydrate, sugars, protein, salt) and a Nutri-Score grade (A to E, coded 0 to 4). A row that repeats the seven
numbers of an earlier row is dropped (training rows first): one product in eight is the same food again under
another code, and a held-out row that copies a training row would make the privacy measure meaningless. The models
work on log(1 + value), standardised with the training split's means and standard deviations ("model space").

    load_table(split)                  X (n, 7) per 100 g, y (n,) grades 0-4                               (given)
    Space(X)                           .to(X) into model space, .back(Z) out of it (clipped at 0)          (given)
    TableFlow                          a flow-matching MLP for rows, conditioned on the grade              (given)
    fit_gauss(Z, y) / sample_gauss(m, y, gen)   one Gaussian (mean, covariance) per grade
    ks(a, b)                           the two-sample Kolmogorov-Smirnov statistic of each column
    tstr(Zs, ys, Zt, yt)               train a classifier on (Zs, ys), its accuracy on (Zt, yt)
    dcr(S, T)                          each row of S: the distance to its closest row of T
    generations(fit, sample, data, n_gen, n, mode, gen)   models trained on the last model's output
"""
import math
import os

import numpy as np
import torch
import torch.nn as nn

COLS = ["energy_kcal", "fat", "saturated_fat", "carbohydrates", "sugars", "protein", "salt"]
NAMES = ["energy", "fat", "saturated fat", "carbohydrate", "sugars", "protein", "salt"]
GRADES = "ABCDE"
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")


def load_table(split):
    import pandas as pd
    d = pd.read_csv(os.path.join(DATA, "food.csv.gz"), dtype={"code": str})
    d = d.dropna(subset=COLS + ["nutriscore_grade"])
    d = d.assign(o=d["split"].map({"train": 0, "val": 1, "test": 2})).sort_values(["o", "code"])
    d = d.drop_duplicates(subset=COLS)                  # the same seven numbers again: kept once, train first
    d = d[d["split"] == split]
    return d[COLS].to_numpy(np.float64), np.array(["ABCDE".index(g) for g in d["nutriscore_grade"]])


class Space:
    def __init__(self, X):
        L = np.log1p(X)
        self.mu, self.sd = L.mean(0), L.std(0)

    def to(self, X):
        return (np.log1p(X) - self.mu) / self.sd

    def back(self, Z):
        return np.clip(np.expm1(Z * self.sd + self.mu), 0, None)


def fit_gauss(Z, y):
    """A dict: grade -> (mean vector, covariance matrix (np.cov of the rows)) for every grade in y."""
    # TODO 9.1: A Gaussian baseline
    raise NotImplementedError("TODO 9.1")


def sample_gauss(model, y, gen):
    """One row for each grade in y, from that grade's Gaussian; gen is a numpy Generator
    (gen.multivariate_normal). Draw the rows of each grade together, grades in increasing order."""
    out = np.zeros((len(y), len(next(iter(model.values()))[0])))
    for c in sorted(set(int(v) for v in y)):
        m, C = model[c]
        out[y == c] = gen.multivariate_normal(m, C, size=int((y == c).sum()))
    return out


def ks(a, b):
    """a (n, d), b (m, d): for each column, max over x of |F_a(x) - F_b(x)|, F the empirical distribution
    functions. Returns an array of d numbers."""
    # TODO 9.2: The Kolmogorov-Smirnov statistic
    raise NotImplementedError("TODO 9.2")


def corr_gap(a, b):
    """The mean absolute difference between the correlation matrices of a and b, above the diagonal."""
    ca, cb = np.corrcoef(a, rowvar=False), np.corrcoef(b, rowvar=False)
    iu = np.triu_indices(a.shape[1], 1)
    return float(np.abs(ca - cb)[iu].mean())


def tstr(Zs, ys, Zt, yt):
    """Train on (Zs, ys) a sklearn LogisticRegression(max_iter=2000) and return its accuracy on (Zt, yt)."""
    # TODO 9.3: Train on synthetic, test on real
    raise NotImplementedError("TODO 9.3")


def dcr(S, T, batch=1000):
    """For each row of S, the Euclidean distance to its closest row of T (an array of len(S))."""
    # TODO 9.4: Distance to the closest record
    raise NotImplementedError("TODO 9.4")


def generations(fit, sample, data, n_gen, n, mode, gen):
    """Generation 0 fits fit(data); each later generation k fits on a training set made from the samples so far:
    mode "replace": only the n rows that generation k - 1's model sampled; mode "accumulate": data and every
    generation's samples together. sample(model, n, gen) draws n rows. Returns the list of n_gen + 1 models."""
    # TODO 9.5: Generations of models
    raise NotImplementedError("TODO 9.5")


class TableFlow(nn.Module):
    """A velocity field for rows: MLP of the row, an embedding of t and an embedding of the grade (5 = none)."""

    def __init__(self, d=7, classes=5, h=256):
        super().__init__()
        self.classes = classes
        self.t = nn.Sequential(nn.Linear(16, h), nn.SiLU())
        self.c = nn.Embedding(classes + 1, h)
        self.net = nn.Sequential(nn.Linear(d, h), nn.SiLU(), nn.Linear(h, h))
        self.out = nn.Sequential(nn.SiLU(), nn.Linear(h, h), nn.SiLU(), nn.Linear(h, d))

    def forward(self, x, t, y):
        f = torch.arange(8, dtype=torch.float32)
        a = t[:, None] * (2.0 ** f)[None, :] * math.pi
        e = torch.cat([torch.sin(a), torch.cos(a)], 1)
        return self.out(self.net(x) + self.t(e) + self.c(y))

    def fit(self, Z, y, steps=3000, batch=256, lr=2e-3, gen=None, p_drop=0.1):
        Z = torch.as_tensor(Z, dtype=torch.float32)
        y = torch.as_tensor(y, dtype=torch.long)
        opt = torch.optim.Adam(self.parameters(), lr=lr)
        sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, steps, eta_min=lr * 0.05)
        for _ in range(steps):
            i = torch.randint(0, len(Z), (batch,), generator=gen)
            x0, yy = Z[i], y[i].clone()
            eps = torch.randn(x0.shape, generator=gen)
            t = torch.rand(batch, generator=gen)
            yy[torch.rand(batch, generator=gen) < p_drop] = self.classes
            xt = (1 - t[:, None]) * x0 + t[:, None] * eps
            loss = ((self(xt, t, yy) - (eps - x0)) ** 2).mean()
            opt.zero_grad()
            loss.backward()
            opt.step()
            sched.step()
        return self

    @torch.no_grad()
    def sample(self, y, steps=50, w=1.0, gen=None):
        y = torch.as_tensor(y, dtype=torch.long)
        x = torch.randn(len(y), self.out[-1].out_features, generator=gen)
        none = torch.full_like(y, self.classes)
        ts = torch.linspace(1, 0, steps + 1)
        for t, tn in zip(ts[:-1], ts[1:]):
            tt = torch.full((len(y),), float(t))
            v = self(x, tt, y)
            if w != 1.0:
                v = self(x, tt, none) + w * (v - self(x, tt, none))
            x = x + (tn - t) * v
        return x.numpy().astype(np.float64)
