"""grader.py (Lab 6): attacks on a model of real-world data, where an attacker cannot change anything freely.

The setting. A marketplace grades each packaged food from the nutrients its seller declares per 100 g: "good" (the
food would get a Nutri-Score of A or B) or not. A seller whose product is graded "not good" may be tempted to
misreport its nutrients a little. The platform's checks reject a declaration that is inconsistent:
    every value >= 0; saturated fat <= fat; sugars <= carbohydrates; fat + carbohydrates + protein + salt <= 100;
    the declared energy within 15% of the energy computed from the nutrients (9 kcal a gram of fat,
    4 of carbohydrates and of protein, 2 of fibre).
And a declaration far from the truth risks a fine if the product is tested, so each nutrient may move by at most a
share `limit` of its true value (at least 0.5 g). The energy follows the other nutrients: the seller keeps the
ratio of declared to computed energy that the true label had.

Features: the eight nutrients of sec.NUTRIENTS, in that order (0 energy, 1 fat, 2 saturated fat, 3 carbohydrates,
4 sugars, 5 fibre, 6 protein, 7 salt).

    computed_energy(X)                  9 fat + 4 carbohydrates + 4 protein + 2 fibre, per row
    feasible(X)                         True for each row that passes the platform's checks
    project(Xn, Xo, limit)              the nearest declaration that the rules allow, from a proposed one
    MLPGrader                           a small network on log(1 + nutrients), standardised             (given)
    pgd_tabular(grader, Xo, limit, steps, lr)   a gradient attack on the network, projected at every step
    greedy(prob, xo, limit, step, max_moves)    a score-only attack: the best single move, again and again
    MONOTONE                            the direction in which each nutrient may only push the grade
    wrong_way(xo, xn)                   the nutrients a declaration moved in a direction that should not help
"""
import numpy as np
import torch

EDIT = [1, 2, 3, 4, 5, 6, 7]                         # what a seller may change; the energy (0) follows


def computed_energy(X):
    """X: (N, 8) or (8,). The energy computed from the nutrients, in kcal per 100 g."""
    # TODO 6.1: The energy of the nutrients
    raise NotImplementedError("TODO 6.1")


def feasible(X, tol=0.15):
    """The platform's checks, row by row (a small slack of 1e-9 on each inequality)."""
    # TODO 6.2: The platform's checks
    raise NotImplementedError("TODO 6.2")


def project(Xn, Xo, limit=0.3):
    """Xn: proposed declarations; Xo: the true values (same shape, (N, 8)). In this order: (1) clip each editable
    nutrient to [x - m, x + m] with m = max(limit * x, 0.5) for its true value x, and to >= 0; (2) saturated fat at
    most fat, sugars at most carbohydrates (lower the part, not the whole); (3) if fat + carbohydrates + protein +
    salt > 100, scale those four down together to sum to 100; (4) the energy: the true declared energy times
    computed_energy(new) / computed_energy(true) (or the computed energy if the true computed energy is 0).
    Returns a new array."""
    # TODO 6.3: The nearest allowed declaration
    raise NotImplementedError("TODO 6.3")


class MLPGrader:
    """A small network on z = (log(1 + X) - mean) / sd: 8 inputs, two hidden layers of 32 (ReLU), one logit of
    "good". fit(X, y) trains it with Adam (seeded); prob(X) gives P(good) as a NumPy array; logit(X_tensor) is
    differentiable with respect to the raw nutrients."""

    def __init__(self, seed=6):
        torch.manual_seed(seed)
        self.net = torch.nn.Sequential(torch.nn.Linear(8, 32), torch.nn.ReLU(), torch.nn.Linear(32, 32),
                                       torch.nn.ReLU(), torch.nn.Linear(32, 1))
        self.seed = seed

    def _z(self, X):
        return (torch.log1p(X.clamp_min(0)) - self.mu) / self.sd

    def logit(self, X):
        return self.net(self._z(X)).squeeze(-1)

    def fit(self, X, y, epochs=300, lr=3e-3):
        Xt = torch.tensor(X, dtype=torch.float32)
        lx = torch.log1p(Xt)
        self.mu, self.sd = lx.mean(0), lx.std(0).clamp_min(1e-6)
        yt = torch.tensor(y, dtype=torch.float32)
        opt = torch.optim.Adam(self.net.parameters(), lr=lr, weight_decay=1e-4)
        for _ in range(epochs):
            loss = torch.nn.functional.binary_cross_entropy_with_logits(self.logit(Xt), yt)
            opt.zero_grad()
            loss.backward()
            opt.step()
        return self

    def prob(self, X):
        with torch.no_grad():
            return torch.sigmoid(self.logit(torch.tensor(np.atleast_2d(X), dtype=torch.float32))).numpy()


def pgd_tabular(grader, Xo, limit=0.3, steps=50, lr=0.05):
    """Raise the grader's logit: from Xo, `steps` times, move every editable nutrient by lr * (its true value +
    1 g) * sign(gradient of the logit) and project. Each row keeps the first projected point that the grader calls
    good (P(good) > 0.5), or the last one. Returns (declarations, success per row)."""
    # TODO 6.4: A projected gradient attack on the network
    raise NotImplementedError("TODO 6.4")


def greedy(prob, xo, limit=0.3, step=0.1, max_moves=30):
    """prob(X) -> P(good) for rows X (any model: only its scores are used). From the true row xo (8 numbers), try
    every single move: one editable nutrient up or down by step * (its true value + 1 g), projected. Take the move
    that raises P(good) most, and repeat until P(good) > 0.5, no move raises it, or max_moves. Returns (the
    declaration, success, the number of moves, the number of rows scored)."""
    # TODO 6.5: A greedy attack with scores only
    raise NotImplementedError("TODO 6.5")


# The direction in which more of each nutrient may only push the grade: -1 (more makes it no better), +1 (more
# makes it no worse), 0 (no constraint). The order of sec.NUTRIENTS.
# TODO 6.6: The monotone constraints
MONOTONE = None


def wrong_way(xo, xn, tol=1e-6):
    """The indices of the constrained nutrients among those a seller edits (EDIT: not the energy, which follows
    them) that the declaration xn moved, from the truth xo, in the direction that MONOTONE says cannot help (more
    of a -1 nutrient, less of a +1 one)."""
    # TODO 6.7: Moves that should not help
    raise NotImplementedError("TODO 6.7")
