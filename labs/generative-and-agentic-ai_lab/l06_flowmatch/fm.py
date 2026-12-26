"""fm.py (Lab 6): flow matching (Lipman and colleagues, 2023; Liu, Gong and Liu, 2023, "rectified flow").

A pair (x_0, x_1) is drawn from a coupling of the data and the noise; the point x_t = (1 - t) x_0 + t x_1 moves
along a straight line with velocity x_1 - x_0. A network v(x, t) is trained to predict that velocity from x_t and
t; its average over the pairs that pass through x_t is a velocity field whose flow carries the noise to the data.
Here t = 0 is the data and t = 1 the noise, as in the course's image model, so sampling runs from t = 1 to t = 0.

    FieldMLP(dim)                      v(x, t) for points in R^dim                                         (given)
    cfm_target(x0, x1, t)              (x_t, x_1 - x_0)
    cfm_loss(net, x0, x1, gen)         the mean squared error of the velocity at a random t per pair
    ot_pairs(x0, x1)                   the pairing of a minibatch that minimises the total squared distance
    integrate(net, x1, steps, keep)    Euler from t = 1 to 0; with keep=True the whole path (steps + 1, n, dim)
    straightness(path)                 1 - (straight-line distance / length of the path), averaged over points
    reflow_pairs(net, n, steps, gen)   pairs (data made by the model, the noise it came from)
    energy_distance(a, b)              a distance between two sets of points (0 when they match)           (given)
"""
import math

import numpy as np
import torch
from torch import nn


class FieldMLP(nn.Module):
    def __init__(self, dim=2, hidden=256, edim=32):
        super().__init__()
        self.edim = edim
        self.net = nn.Sequential(nn.Linear(dim + edim, hidden), nn.SiLU(), nn.Linear(hidden, hidden), nn.SiLU(),
                                 nn.Linear(hidden, hidden), nn.SiLU(), nn.Linear(hidden, dim))

    def forward(self, x, t):
        half = self.edim // 2
        freqs = torch.exp(-math.log(1000.0) * torch.arange(half) / half)
        a = 50.0 * t[:, None] * freqs[None, :]
        return self.net(torch.cat([x, torch.sin(a), torch.cos(a)], dim=1))


def cfm_target(x0, x1, t):
    """x0, x1: (B, d); t: (B,). Returns (x_t, target) with x_t = (1 - t) x0 + t x1 and target = x1 - x0."""
    # TODO 6.1: A point on the straight path, and its velocity
    raise NotImplementedError("TODO 6.1")


def cfm_loss(net, x0, x1, gen=None):
    """t ~ U(0, 1) for each pair (from gen); mean over the batch and the coordinates of (net(x_t, t) - target)^2."""
    # TODO 6.2: The flow-matching loss
    raise NotImplementedError("TODO 6.2")


def ot_pairs(x0, x1):
    """Reorders x1 so that the pairs (x0[i], x1[i]) minimise the sum of squared distances over the minibatch
    (the assignment problem, solved exactly by scipy.optimize.linear_sum_assignment). Returns the reordered x1."""
    # TODO 6.3: Pairs by minibatch optimal transport
    raise NotImplementedError("TODO 6.3")


def integrate(net, x1, steps, keep=False):
    """Euler steps from t = 1 to t = 0 on a uniform grid: x <- x - (1 / steps) v(x, t). Returns x at t = 0, or with
    keep=True the stacked path of every state, shape (steps + 1, n, d)."""
    # TODO 6.4: Sampling by Euler steps
    raise NotImplementedError("TODO 6.4")


def straightness(path):
    """path: (K + 1, n, d). For each point, 1 - |x_end - x_start| / (sum of the lengths of its K segments); the mean
    over the points. 0 for straight paths; larger for curved ones."""
    # TODO 6.5: How straight are the paths?
    raise NotImplementedError("TODO 6.5")


def reflow_pairs(net, n, steps=100, gen=None, dim=2):
    """n noise points x1 (from gen) carried to t = 0 by `steps` Euler steps of net: returns (x0 made, x1). Training a
    new field on these pairs straightens the flow (Liu and colleagues' "reflow")."""
    # TODO 6.6: Pairs for reflow
    raise NotImplementedError("TODO 6.6")


def energy_distance(a, b, n=2000):
    """2 E|a - b| - E|a - a'| - E|b - b'| on the first n points of each set: 0 when the two distributions are
    equal, larger the more they differ."""
    a, b = torch.as_tensor(a[:n]), torch.as_tensor(b[:n])
    return float(2 * torch.cdist(a, b).mean() - torch.cdist(a, a).mean() - torch.cdist(b, b).mean())


def train(net, sample_pair, steps, batch=512, lr=1e-3, gen=None):
    """Adam on cfm_loss; sample_pair(batch, gen) -> (x0, x1). Returns the losses."""
    opt = torch.optim.Adam(net.parameters(), lr=lr)
    losses = []
    for _ in range(steps):
        x0, x1 = sample_pair(batch, gen)
        loss = cfm_loss(net, x0, x1, gen)
        opt.zero_grad()
        loss.backward()
        opt.step()
        losses.append(loss.item())
    return losses
