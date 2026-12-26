"""bayes.py (Lab 4): Bayesian inference, with a prior, a likelihood and a posterior.

Part 1. What share of a brand's products is ultra-processed (NOVA 4)? A brand with one product, which is NOVA 4,
does not make 100% of its products ultra-processed. The Beta prior and the binomial likelihood give a Beta
posterior; a prior learnt from all the brands (empirical Bayes) pulls small brands towards the typical brand.
Part 2. Energy from fat, carbohydrates and protein (the factors 9, 4 and 4 of Machine Learning, Lab 3), with a Gaussian prior
on the weights: the posterior says how sure we are of each factor, and how sure of each prediction.

    beta_posterior(k, n, a, b)     the Beta(a + k, b + n - k) posterior: its mean and 95% credible interval
    brand_table(p)                 for each brand: n products with a NOVA group, k of them NOVA 4 (given)
    fit_prior(t)                   (a, b) of the Beta prior that makes the brands' counts most probable
    shrink(t, a, b)                the table with the raw share k/n and the posterior mean (k + a) / (n + a + b)
    blr_posterior(X, y, alpha, beta)   mean m and covariance S of the weights: prior N(0, I/alpha), noise precision beta
    blr_predict(m, S, beta, X)     the predictive mean and standard deviation at the rows of X
    energy_factors(p, n, seed)     BayesianRidge on n products: the factors and their posterior standard deviations
"""
import os
import sys

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.stats import beta as beta_dist
from scipy.stats import betabinom
from sklearn.linear_model import BayesianRidge

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdata  # noqa: E402

MACROS = ["fat", "carbohydrates", "protein"]


def beta_posterior(k, n, a=1.0, b=1.0):
    """A dict: "a" and "b" of the posterior Beta(a + k, b + n - k), its "mean" and the equal-tailed 95% interval
    "lo" and "hi" (the 2.5% and 97.5% points, beta_dist.ppf)."""
    # TODO 4.1: Beta prior, binomial likelihood, Beta posterior
    raise NotImplementedError("TODO 4.1")


def brand_table(p):
    """Given: the training products with a brand and a NOVA group, counted by brand: a DataFrame, index brand_key,
    columns "n" (products) and "k" (of them NOVA 4)."""
    tr = labdata.split(p)[0]
    d = tr[tr["nova_group"].notna() & tr["brand_key"].notna()]
    return d.assign(k=(d["nova_group"] == 4).astype(int)).groupby("brand_key").agg(n=("code", "size"), k=("k", "sum"))


def fit_prior(t):
    """Empirical Bayes: the (a, b) that maximise the sum over brands of betabinom.logpmf(k, n, a, b), the probability
    of each brand's count when its share is drawn from Beta(a, b). Minimise the negative with scipy's minimize over
    (log a, log b) from (0, 0), so that a and b stay positive."""
    # TODO 4.2: A prior learnt from all the brands
    raise NotImplementedError("TODO 4.2")


def shrink(t, a, b):
    """A copy of t with two more columns: "raw" = k / n and "shrunk" = (k + a) / (n + a + b)."""
    # TODO 4.3: Shrinkage: small brands are pulled towards the typical brand
    raise NotImplementedError("TODO 4.3")


def blr_posterior(X, y, alpha, beta):
    """Prior w ~ N(0, I / alpha), likelihood y ~ N(X w, I / beta). Posterior covariance
    S = (alpha I + beta X^T X)^(-1) and mean m = beta S X^T y. Return (m, S)."""
    # TODO 4.4: Bayesian linear regression: the posterior of the weights
    raise NotImplementedError("TODO 4.4")


def blr_predict(m, S, beta, X):
    """The predictive distribution at each row x of X: mean x m, standard deviation sqrt(1 / beta + x S x^T).
    Return (mean, sd), two arrays."""
    # TODO 4.5: The predictive distribution: noise plus doubt about the weights
    raise NotImplementedError("TODO 4.5")


def energy_factors(p, n=None, seed=0):
    """BayesianRidge(fit_intercept=False) of energy_kcal on MACROS, fitted to the training products that have all
    three (all of them if n is None, else a sample of n, DataFrame.sample(n, random_state=seed)). It learns alpha_
    (the noise precision) and lambda_ (the precision of the prior) from the data. Return a DataFrame, index MACROS,
    columns "factor" (coef_) and "sd" (the square roots of the diagonal of sigma_), and the fitted model."""
    # TODO 4.6: The energy factors, and how sure we are of them
    raise NotImplementedError("TODO 4.6")
