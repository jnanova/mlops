"""contextual.py (Lab 2): a contextual bandit made from real data, learnt online and evaluated from logs.

The data: 4,799 packaged foods sold in India (Open Food Facts), each with its nutrients per 100 g and its Nutri-Score
grade, a to e. As a bandit (the "supervised-to-bandit" conversion used to test contextual bandits): a product's
nutrients are the context x, the five grades are the arms, and the reward is 1 if the arm played is the product's
grade, else 0. The learner sees only the reward of the arm it played, never the right grade.

    ARMS                               the five arms, "a" to "e"
    load_foods()                       the products as a DataFrame (data/foods.csv)                      (given)
    contexts(df)                       the context vector of every product: 1, the standardised logs of the eight
                                       nutrients, and fibre_given
    LinUCB(k, d, alpha, lam=1.0)       one ridge regression per arm with an upper confidence bound:
        .choose(x, rng)                    the arm with the largest theta_a . x + alpha sqrt(x A_a^-1 x)
        .update(x, a, r)                   A_a += x x^T (by Sherman and Morrison, on A_a^-1), b_a += r x
        .scores(X)                         theta_a . x for every row of X and every arm: the greedy scores (given)
    ips(target, logged, r, p)          the value of a target policy from logs, by inverse propensity scoring
    snips(target, logged, r, p)        the same, self-normalised
    fit_rewards(X, logged, r, k, lam)  the direct method's model: a ridge regression of r on x for each arm
    direct(target, rhat)               the value by the model alone
    doubly_robust(target, logged, r, p, rhat)   the model, corrected by importance weights
In the functions of evaluation, target and logged are arrays (n,) of arms, r the logged rewards (n,), p the
probabilities with which the logger chose the logged arms (n,), and rhat an array (n, k) of predicted rewards.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import rl  # noqa: E402

ARMS = ["a", "b", "c", "d", "e"]
NUTRIENTS = ["energy_kcal", "fat", "saturated_fat", "carbohydrates", "sugars", "protein", "salt", "fibre"]


def load_foods():
    import pandas as pd
    return pd.read_csv(rl.data_path("foods.csv"), dtype={"code": str}, keep_default_na=False)


def contexts(df):
    """Returns X (n, 10) of float64: a column of ones; then log(1 + value) of each nutrient of NUTRIENTS (in that
    order), each standardised to mean 0 and standard deviation 1 over the rows of df; then fibre_given (0 or 1)."""
    # TODO 2.1: The context vectors
    raise NotImplementedError("TODO 2.1")


class LinUCB:
    """Disjoint LinUCB (Li, Chu, Langford and Schapire, 2010): for arm a, A_a = lam I + sum of x x^T over the rounds
    in which a was played, b_a = sum of r x over them, theta_a = A_a^-1 b_a. Keeps Ainv[a] = A_a^-1 up to date."""

    def __init__(self, k, d, alpha, lam=1.0):
        self.alpha = alpha
        self.Ainv = np.stack([np.eye(d) / lam for _ in range(k)])
        self.b = np.zeros((k, d))

    def choose(self, x, rng):
        """x: one context (d,). The arm with the largest upper bound theta_a . x + alpha sqrt(x^T A_a^-1 x), ties
        broken at random."""
        # TODO 2.2: LinUCB's choice
        raise NotImplementedError("TODO 2.2")

    def update(self, x, a, r):
        """After playing arm a in context x and seeing reward r: A_a += x x^T, kept as its inverse by the
        Sherman-Morrison formula (A + x x^T)^-1 = A^-1 - (A^-1 x)(A^-1 x)^T / (1 + x^T A^-1 x); and b_a += r x."""
        # TODO 2.3: LinUCB's update
        raise NotImplementedError("TODO 2.3")

    def scores(self, X):
        """theta_a . x for every row of X (n, d) and every arm: an array (n, k)."""
        theta = np.einsum("kij,kj->ki", self.Ainv, self.b)
        return X @ theta.T


def ips(target, logged, r, p):
    """Inverse propensity scoring: the mean over the logged rounds of 1[target = logged] r / p."""
    # TODO 2.4: Inverse propensity scoring
    raise NotImplementedError("TODO 2.4")


def snips(target, logged, r, p):
    """Self-normalised IPS: sum(w r) / sum(w) with the weights w = 1[target = logged] / p (0 if every weight is 0)."""
    # TODO 2.5: Self-normalised IPS
    raise NotImplementedError("TODO 2.5")


def fit_rewards(X, logged, r, k, lam=1.0):
    """The direct method's reward model: for each arm a, the ridge regression of r on X over the rounds in which a
    was logged, theta_a = (lam I + X_a^T X_a)^-1 X_a^T r_a. Returns the predictions X theta_a for every row of X and
    every arm, an array (n, k)."""
    # TODO 2.6: The reward model of the direct method
    raise NotImplementedError("TODO 2.6")


def direct(target, rhat):
    """The direct method: the mean over the rounds of the predicted reward of the target's arm, rhat[i, target[i]]."""
    # TODO 2.7: The direct method
    raise NotImplementedError("TODO 2.7")


def doubly_robust(target, logged, r, p, rhat):
    """Doubly robust: the mean of rhat[i, target[i]] + 1[target = logged] (r - rhat[i, logged[i]]) / p: the model's
    prediction, corrected by the importance-weighted error of the model where the logger did what the target does."""
    # TODO 2.8: Doubly robust
    raise NotImplementedError("TODO 2.8")
