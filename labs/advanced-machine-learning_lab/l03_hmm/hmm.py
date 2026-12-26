"""hmm.py (Lab 3): a hidden Markov model of a packing line.

A machine fills packets of 200 g. Most of the time it works normally (state 0); now and then it starts to drift
(state 1) and stays drifting for a while. Nobody sees the state. The weigher sees each packet and reports it as
under weight (0), on weight (1) or over weight (2). From the reports alone, when was the machine drifting? The model
and a sequence with a known truth come from mlhelp: LINE_START (pi), LINE_TRANS (A) and LINE_EMIT (B).

    brute_force_likelihood(obs, pi, A, B)    p(obs) by adding up every one of the 2^n paths of states (short obs only)
    forward(obs, pi, A, B)         (alpha, loglik): the scaled forward variables (each row sums to 1) and log p(obs)
    backward(obs, A, B, c)         the backward variables, scaled with the same constants c as forward
    posteriors(obs, pi, A, B)      gamma: n x 2, p(state at t | all the reports)
    viterbi(obs, pi, A, B)         the single most probable path of states, by dynamic programming in log space
    baum_welch(obs, pi, A, B, iters)   EM for an HMM: the parameters re-estimated from the reports alone (given)
"""
import itertools

import numpy as np


def brute_force_likelihood(obs, pi, A, B):
    """sum over all paths s_1 ... s_n of pi[s_1] B[s_1, o_1] times the product over t > 1 of A[s_(t-1), s_t] B[s_t, o_t].
    Exponential in n: use it only to check forward on a few reports."""
    # TODO 3.1: The likelihood by brute force: every path of states
    raise NotImplementedError("TODO 3.1")


def forward(obs, pi, A, B):
    """alpha[0] = pi * B[:, o_0]; alpha[t] = (alpha[t-1] @ A) * B[:, o_t]. After each step divide the row by its sum
    c[t], so that it sums to 1 (alpha[t] is then p(state at t | reports up to t)), and keep c. log p(obs) is the sum
    of log c[t]. Return (alpha, c, loglik)."""
    # TODO 3.2: The forward algorithm, scaled so that nothing underflows
    raise NotImplementedError("TODO 3.2")


def backward(obs, A, B, c):
    """beta[n-1] = 1; beta[t] = A @ (B[:, o_(t+1)] * beta[t+1]) / c[t+1]: the backward variables with the scaling
    constants of forward, so that alpha[t] * beta[t] is the posterior of the state at t."""
    # TODO 3.3: The backward pass
    raise NotImplementedError("TODO 3.3")


def posteriors(obs, pi, A, B):
    """gamma = alpha * beta, row by row (each row sums to 1): p(state at t | all the reports, before and after t)."""
    # TODO 3.4: Forward-backward: what the reports say about each moment
    raise NotImplementedError("TODO 3.4")


def viterbi(obs, pi, A, B):
    """delta[0] = log pi + log B[:, o_0]; delta[t, j] = max over i of (delta[t-1, i] + log A[i, j]) + log B[j, o_t],
    remembering the best i in back[t, j]. The path ends in the best state of delta[n-1] and is traced back."""
    # TODO 3.5: Viterbi: the best path, by dynamic programming
    raise NotImplementedError("TODO 3.5")


def baum_welch(obs, pi, A, B, iters=50):
    """Given. EM for an HMM (Baum-Welch): the E step is forward-backward (gamma, and xi[t, i, j], the posterior of a
    move from i at t to j at t+1); the M step counts the expected starts, moves and reports. Returns (pi, A, B,
    history of the log-likelihood). Uses forward and backward."""
    obs = np.asarray(obs)
    pi, A, B = np.array(pi, dtype=float), np.array(A, dtype=float), np.array(B, dtype=float)
    hist = []
    for _ in range(iters):
        alpha, c, ll = forward(obs, pi, A, B)
        beta = backward(obs, A, B, c)
        hist.append(ll)
        gamma = alpha * beta
        xi = alpha[:-1, :, None] * A[None] * (B[:, obs[1:]].T * beta[1:])[:, None, :] / c[1:, None, None]
        pi = gamma[0]
        A = xi.sum(axis=0) / xi.sum(axis=(0, 2))[:, None]
        B = np.stack([gamma[obs == k].sum(axis=0) for k in range(B.shape[1])], axis=1) / gamma.sum(axis=0)[:, None]
    return pi, A, B, hist
