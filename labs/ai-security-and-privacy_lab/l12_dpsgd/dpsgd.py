"""dpsgd.py (Lab 12): training with differential privacy, accounting for it, and auditing it.

A training algorithm is (epsilon, delta)-differentially private (Dwork et al., 2006) if adding or removing any one
example changes the probability of any set of outcomes by at most a factor e^epsilon, plus delta. DP-SGD (Abadi et
al., 2016) makes stochastic gradient descent private: each example's gradient is clipped to norm C, so that no
example can move the model by more than C, and Gaussian noise of standard deviation sigma * C is added to the sum.
Batches are drawn by Poisson sampling (each example joins a batch with probability q), and the privacy of many
such steps is counted in Renyi differential privacy (Mironov, 2017; Mironov et al., 2019) and then converted to
(epsilon, delta). An audit (Jagielski et al., 2020; Nasr et al., 2021) trains many models with and without one
chosen example, the canary, and measures how well a test tells them apart: that gives a lower bound on epsilon.
    per_example_grads(model, x, y)            the gradient of every example's loss, one row each
    clip_and_noise(grads, C, sigma, gen)      the clipped sum plus noise, and the norms before clipping
    dp_step(model, x, y, C, sigma, lr, expected, gen)   one step of DP-SGD
    poisson_batch(n, q, gen)                  the indices of one Poisson-sampled batch
    rdp_sgm(q, sigma, alpha)                  the Renyi DP of one step of the subsampled Gaussian, integer alpha
    eps_from_rdp(rdp, alphas, delta)          (epsilon, best alpha) from the RDP of the whole training
    noise_for_eps(eps, q, steps, delta)       the smallest sigma that keeps the training within epsilon
    eps_lower_bound(fp, n_out, fn, n_in, delta, conf)   epsilon that an audit proves, with confidence conf
"""
import math

import torch
import torch.nn.functional as F

ALPHAS = list(range(2, 65)) + [80, 96, 128, 192, 256]


def per_example_grads(model, x, y):
    """A dict name -> tensor (B, *shape of the parameter): the gradient of the cross-entropy of each example of the
    batch, from torch.func (functional_call, grad and vmap): one backward pass for the whole batch."""
    # TODO 12.1: Per-example gradients
    raise NotImplementedError("TODO 12.1")


def clip_and_noise(grads, C, sigma, gen):
    """grads: the dict of per_example_grads. Each example's gradient (all its parameters together) is scaled by
    min(1, C / its L2 norm); the scaled gradients are summed; noise sigma * C * N(0, 1) is added to every
    coordinate (torch.randn with generator gen, one draw a parameter, in the order of the dict). Returns (a dict
    name -> the noisy sum, the norms of the examples' gradients before clipping)."""
    # TODO 12.2: Clipping and noise
    raise NotImplementedError("TODO 12.2")


def poisson_batch(n, q, gen):
    """Poisson sampling: each of the n examples joins the batch with probability q (torch.rand(n, generator=gen)
    < q). Returns the indices; the batch may even be empty."""
    return torch.nonzero(torch.rand(n, generator=gen) < q).squeeze(1)


def dp_step(model, x, y, C, sigma, lr, expected, gen):
    """One step of DP-SGD on the batch (x, y): every parameter moves by -lr * (noisy sum) / expected, where
    expected = q * n is the expected batch size (dividing by the actual size would leak it). An empty batch still
    adds noise. Returns the norms of the examples' gradients."""
    # TODO 12.3: A step of DP-SGD
    raise NotImplementedError("TODO 12.3")


def rdp_sgm(q, sigma, alpha):
    """The Renyi differential privacy of order alpha (an integer >= 2) of one step of the Poisson-subsampled
    Gaussian mechanism with sampling rate q and noise multiplier sigma (Mironov et al., 2019):
        1 / (alpha - 1) * log sum_{k=0..alpha} binom(alpha, k) (1 - q)^(alpha - k) q^k exp((k^2 - k) / (2 sigma^2))
    computed with logarithms (a log-sum-exp), since the terms overflow for large alpha. q = 1 gives
    alpha / (2 sigma^2), the Gaussian mechanism; sigma = 0 gives infinity."""
    # TODO 12.4: The privacy of one step
    raise NotImplementedError("TODO 12.4")


def eps_from_rdp(rdp, alphas, delta):
    """rdp[i]: the Renyi DP of order alphas[i] of the whole training (steps x one step: RDP adds up). Converts each
    to (epsilon, delta) with the conversion of Balle et al. (2020),
        epsilon = rdp + log((alpha - 1) / alpha) - (log(delta) + log(alpha)) / (alpha - 1),
    and returns (the smallest epsilon, the alpha that gives it)."""
    # TODO 12.5: From Renyi DP to (epsilon, delta)
    raise NotImplementedError("TODO 12.5")


def epsilon(q, sigma, steps, delta, alphas=ALPHAS):
    return eps_from_rdp([steps * rdp_sgm(q, sigma, a) for a in alphas], alphas, delta)[0]


def noise_for_eps(eps, q, steps, delta, lo=0.3, hi=50.0, iters=40):
    """The smallest noise multiplier sigma in [lo, hi] for which epsilon(q, sigma, steps, delta) <= eps, by
    bisection (epsilon falls as sigma grows)."""
    # TODO 12.6: The noise for a budget
    raise NotImplementedError("TODO 12.6")


def clopper_pearson_upper(k, n, conf=0.95):
    """A one-sided upper confidence bound on a proportion after k successes in n trials."""
    from scipy.stats import beta
    return 1.0 if k >= n else float(beta.ppf(conf, k + 1, n - k))


def eps_lower_bound(fp, n_out, fn, n_in, delta, conf=0.95):
    """An audit's result. A test said "the canary was in" for fp of the n_out models trained without it (false
    positives) and "out" for fn of the n_in models trained with it (false negatives). With FPR and FNR replaced by
    their one-sided Clopper-Pearson upper bounds (each at confidence 1 - (1 - conf) / 2, so that both hold together
    with confidence conf), any (epsilon, delta)-DP training must satisfy FPR + e^epsilon FNR >= 1 - delta and
    FNR + e^epsilon FPR >= 1 - delta; so epsilon >= the larger of log((1 - delta - FPR) / FNR) and
    log((1 - delta - FNR) / FPR). Returns that bound (0 if neither is positive)."""
    # TODO 12.7: What an audit proves
    raise NotImplementedError("TODO 12.7")
