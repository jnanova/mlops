"""ddpm.py (Lab 4): denoising diffusion probabilistic models (Ho, Jain and Abbeel, 2020).

The forward process adds Gaussian noise in T small steps: q(x_t | x_{t-1}) = N(sqrt(1 - beta_t) x_{t-1}, beta_t I),
t = 1 ... T. With alpha_t = 1 - beta_t and abar_t = alpha_1 alpha_2 ... alpha_t it has a closed form,
q(x_t | x_0) = N(sqrt(abar_t) x_0, (1 - abar_t) I). A network eps_theta(x_t, t) is trained to predict the noise
that was added; sampling runs the learnt reverse process from pure noise. Index t runs over 0 ... T-1 in the arrays
of this file: arrays[t] belongs to step t + 1 of the formulas.

    linear_schedule(T, beta_1, beta_T)   the betas rising linearly, as in Ho and colleagues
    cosine_schedule(T, s)                the betas of Nichol and Dhariwal's cosine schedule (abar_t = f(t) / f(0))
    Schedule(betas)                      betas, alphas and abar as tensors                                 (given)
    q_sample(x0, t, eps, sched)          x_t from x_0 in one step
    ddpm_loss(net, x0, sched, gen)       the "simple" loss: mean squared error of the predicted noise
    p_step(net, xt, t, sched, z, clip)   one step of ancestral sampling, x_t -> x_{t-1}; clip: through x0_hat
    sample(net, n, shape, sched, gen, keep, clip)   the whole reverse process from pure noise
    TimeMLP(dim)                         the noise predictor for points in the plane                       (given)
"""
import math

import torch
from torch import nn


def linear_schedule(T=1000, beta_1=1e-4, beta_T=0.02):
    """T betas evenly spaced from beta_1 to beta_T (float64 tensor)."""
    # TODO 4.1: The linear schedule
    raise NotImplementedError("TODO 4.1")


def cosine_schedule(T=1000, s=0.008):
    """abar(t) = f(t) / f(0) with f(t) = cos^2(((t / T) + s) / (1 + s) * pi / 2) for t = 0 ... T; the betas are
    1 - abar(t) / abar(t - 1), t = 1 ... T, clipped to at most 0.999 (float64 tensor of length T)."""
    # TODO 4.2: The cosine schedule
    raise NotImplementedError("TODO 4.2")


class Schedule:
    def __init__(self, betas):
        self.betas = betas.double()
        self.alphas = 1 - self.betas
        self.abar = torch.cumprod(self.alphas, 0)
        self.T = len(betas)


def _b(v, x):
    return v.float().view(-1, *([1] * (x.dim() - 1)))


def q_sample(x0, t, eps, sched):
    """x0: (B, ...); t: (B,) indices 0 ... T-1; eps like x0. Returns sqrt(abar_t) x0 + sqrt(1 - abar_t) eps."""
    # TODO 4.3: The forward process in one step
    raise NotImplementedError("TODO 4.3")


def ddpm_loss(net, x0, sched, gen=None):
    """For each example draw t uniformly from 0 ... T-1 and eps ~ N(0, I) (both from gen), form x_t, and return
    the mean over every number of (net(x_t, (t + 1) / T) - eps)^2. The network receives the time as a number in
    (0, 1]."""
    # TODO 4.4: The noise-prediction loss
    raise NotImplementedError("TODO 4.4")


def p_step(net, xt, t, sched, z, clip=None):
    """One step of ancestral sampling at index t (an int; 0 is the last step): with eps_hat = net(x_t, (t + 1) / T),
    mean = (x_t - beta_t / sqrt(1 - abar_t) eps_hat) / sqrt(alpha_t); returns mean + sqrt(beta_t) z for t > 0 and
    the mean alone for t = 0. z is the standard normal noise, drawn by the caller.
    With clip = c, the same mean is computed through the predicted clean data instead: x0_hat = (x_t -
    sqrt(1 - abar_t) eps_hat) / sqrt(abar_t), clamped to [-c, c], and mean = sqrt(abar_{t-1}) beta_t / (1 - abar_t)
    x0_hat + sqrt(alpha_t) (1 - abar_{t-1}) / (1 - abar_t) x_t, with abar_{-1} = 1 (for images in [-1, 1])."""
    # TODO 4.5: One step of the reverse process
    raise NotImplementedError("TODO 4.5")


def sample(net, n, shape, sched, gen=None, keep=(), clip=None):
    """Starts from x_T ~ N(0, I) of shape (n, *shape) and applies p_step (with clip) for t = T-1 down to 0, drawing
    each z from gen. Returns (x_0, {t: x_t for t in keep}) (the states after the step at each index in keep)."""
    # TODO 4.6: Sampling
    raise NotImplementedError("TODO 4.6")


class TimeMLP(nn.Module):
    """eps_theta(x, t) for x in R^dim: the time's sinusoidal embedding is joined to x, then three hidden layers."""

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
