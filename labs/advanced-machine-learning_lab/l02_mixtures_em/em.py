"""em.py (Lab 2): Gaussian mixtures and the EM algorithm, in one dimension.

A mixture says that each point came from one of K normal distributions, chosen with probabilities w_1 ... w_K, but
not which. The EM algorithm fits it by alternating two easy steps: guess, for every point, how likely each component
is to have made it (E), then refit each component to the points in proportion to those guesses (M). Each round
raises the likelihood. First on data with a known truth (mlhelp.mixture_1d), then on the energy of the products.

    e_step(x, w, mu, sd)           the responsibilities: an n x K array, row i = p(component k | x_i)
    m_step(x, r)                   (w, mu, sd) refitted from the responsibilities
    log_likelihood(x, w, mu, sd)   the sum over points of log of the mixture density
    em(x, w, mu, sd, iters)        (w, mu, sd, history): EM from a start, with the log-likelihood after every round
    bic_table(x, ks)               BIC and AIC of GaussianMixture(k) for each k
    hard_em(x, mu, iters)          k-means in one dimension, as EM with every point given wholly to its nearest centre
"""
import numpy as np
import pandas as pd
from scipy.special import logsumexp
from scipy.stats import norm
from sklearn.mixture import GaussianMixture


def _log_parts(x, w, mu, sd):
    """n x K: log w_k + log N(x_i; mu_k, sd_k)."""
    x = np.asarray(x, dtype=float).ravel()[:, None]
    return np.log(np.asarray(w))[None] + norm.logpdf(x, np.asarray(mu)[None], np.asarray(sd)[None])


def e_step(x, w, mu, sd):
    """r[i, k] = w_k N(x_i; mu_k, sd_k) / sum over j of w_j N(x_i; mu_j, sd_j), computed in log space."""
    # TODO 2.1: The E step: who made each point?
    raise NotImplementedError("TODO 2.1")


def m_step(x, r):
    """N_k = sum of column k of r; w_k = N_k / n; mu_k = sum r_ik x_i / N_k; sd_k = sqrt(sum r_ik (x_i - mu_k)^2 / N_k).
    Return the three arrays."""
    # TODO 2.2: The M step: weighted means and spreads
    raise NotImplementedError("TODO 2.2")


def log_likelihood(x, w, mu, sd):
    """sum over i of log sum over k of w_k N(x_i; mu_k, sd_k)."""
    # TODO 2.3: The log-likelihood of a mixture: a log of a sum
    raise NotImplementedError("TODO 2.3")


def em(x, w, mu, sd, iters=100):
    """iters rounds of e_step then m_step from the start (w, mu, sd). Return (w, mu, sd, history), history a list
    of the log-likelihood at the start and after every round (iters + 1 numbers)."""
    # TODO 2.4: EM: E, M, E, M, ... and the likelihood never falls
    raise NotImplementedError("TODO 2.4")


def bic_table(x, ks):
    """A DataFrame, index ks (named "k"), columns "BIC" and "AIC" of GaussianMixture(k, n_init=5, random_state=0)
    fitted to x (as one column)."""
    # TODO 2.5: How many components? BIC and AIC
    raise NotImplementedError("TODO 2.5")


def hard_em(x, mu, iters=50):
    """k-means in one dimension: give every point wholly to its nearest centre (a hard E step), then move each
    centre to the mean of its points (the M step with equal, fixed spreads). Return the sorted centres."""
    # TODO 2.6: k-means is EM with hard guesses
    raise NotImplementedError("TODO 2.6")
