"""samplers.py (Lab 5): sampling from the course's flow-matching U-Net (models/fashion_flow.safetensors).

The network was trained on the straight path x_t = (1 - t) x_0 + t eps (t = 0 the data, t = 1 pure noise) to
predict the velocity v = eps - x_0, given x_t, t and a class y (10 = no class). From one prediction v we can read
the clean image and the noise, x0_hat = x_t - t v and eps_hat = x_t + (1 - t) v, and the score of p_t,
grad log p_t(x_t) = -eps_hat / t. Every sampler below integrates from t = 1 to t = 0 on a grid of times.

    predictions(v, xt, t)                 (x0_hat, eps_hat) from a velocity
    score(v, xt, t)                       the score -eps_hat / t
    time_grid(steps, shift=1.0)           the times 1 = t_0 > t_1 > ... > t_steps = 0; shift > 1 spends more steps
                                          at high noise (the shifted schedule of Esser and colleagues, 2024)
    euler(net, x, y, ts)                  the probability-flow ODE dx/dt = v by Euler steps
    heun(net, x, y, ts)                   Heun's method: an Euler step, then the average of the two slopes
    ddim_step(x0_hat, eps_hat, t, t_next, z, eta)   the step from t to t_next; eta = 0 deterministic (DDIM),
                                          eta = 1 the ancestral step of DDPM
    stochastic(net, x, y, ts, eta, gen)   the DDIM-style sampler with eta (eta = 0: deterministic)
    count_nfe(net)                        wraps a network so that it counts its evaluations                (given)
"""
import math

import torch


def bt(t, x):
    """A time t (number or (B,) tensor) shaped to multiply x of shape (B, ...)."""
    t = torch.as_tensor(t, dtype=x.dtype)
    if t.dim() == 0:
        return t
    return t.view(-1, *([1] * (x.dim() - 1)))


def predictions(v, xt, t):
    """Returns (x0_hat, eps_hat) = (x_t - t v, x_t + (1 - t) v)."""
    # TODO 5.1: The clean image and the noise from a velocity
    raise NotImplementedError("TODO 5.1")


def score(v, xt, t):
    """The score of the noisy distribution at time t > 0: -eps_hat / t (the noise of x_t has standard deviation t)."""
    # TODO 5.2: The score
    raise NotImplementedError("TODO 5.2")


def time_grid(steps, shift=1.0):
    """steps + 1 times from 1 down to 0: u = 1, 1 - 1/steps, ..., 0, mapped by t = shift u / (1 + (shift - 1) u)."""
    # TODO 5.3: The grid of times
    raise NotImplementedError("TODO 5.3")


def _v(net, x, t, y):
    return net(x, torch.full((x.shape[0],), float(t)), y)


def euler(net, x, y, ts):
    """x: the noise at t = ts[0] = 1. For each interval, x <- x + (t_next - t) v(x, t). Returns x at ts[-1]."""
    # TODO 5.4: Euler steps
    raise NotImplementedError("TODO 5.4")


def heun(net, x, y, ts):
    """Heun's method: v1 = v(x, t); x_e = x + h v1; if t_next > 0, v2 = v(x_e, t_next) and x <- x + h (v1 + v2) / 2,
    else x <- x_e (h = t_next - t). Two evaluations a step except the last."""
    # TODO 5.5: Heun steps
    raise NotImplementedError("TODO 5.5")


def ddim_step(x0_hat, eps_hat, t, t_next, z, eta):
    """The step of Song, Meng and Ermon's DDIM (2021) written for the path x_t = a_t x_0 + s_t eps with a_t = 1 - t
    and s_t = t. Going from t to s = t_next < t, the noise added is c z with c^2 = eta^2 (s_t^2 - r^2 s_s^2) s_s^2 /
    s_t^2, where r = a_t / a_s (the variance of q(x_s | x_t, x_0) times eta^2); then
        x_s = a_s x0_hat + sqrt(s_s^2 - c^2) eps_hat + c z.
    eta = 0 keeps the predicted noise (deterministic: an Euler step on this path); eta = 1 is DDPM's ancestral step."""
    # TODO 5.6: The DDIM step
    raise NotImplementedError("TODO 5.6")


def stochastic(net, x, y, ts, eta, gen=None):
    """For each interval: v at (x, t), the predictions, and ddim_step from t to t_next with z drawn from gen."""
    # TODO 5.7: The stochastic sampler
    raise NotImplementedError("TODO 5.7")


class count_nfe(torch.nn.Module):
    """Wraps a network and counts the images it has been evaluated on (nfe = evaluations per image)."""

    def __init__(self, net):
        super().__init__()
        self.net, self.calls, self.images = net, 0, 0

    def forward(self, x, t, y=None):
        self.calls += 1
        self.images += x.shape[0]
        return self.net(x, t, y)
