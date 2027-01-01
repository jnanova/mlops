"""Intervals, tests, corrections and power for comparing two or more methods.

`d` is always an array of paired differences: one number for each run (or data set), the
score of method A minus the score of method B under the same conditions. `a` and `b` are
arrays of 0 and 1: was each test item answered correctly by A, by B?
"""
import numpy as np
from scipy import stats as st


def t_interval(d, level=0.95):
    """Mean difference and its t interval, if the values of d are independent."""
    d = np.asarray(d, float)
    half = st.t.ppf(0.5 + level / 2, len(d) - 1) * d.std(ddof=1) / np.sqrt(len(d))
    return d.mean(), d.mean() - half, d.mean() + half


def corrected_interval(d, n_train, n_test, level=0.95):
    """The interval of Nadeau and Bengio (2003) for repeated random splits.

    Runs that split the same data again share most of their training names, so their
    differences are not independent. The variance of the mean gets the factor
    1/J + n_test/n_train instead of 1/J, where J is the number of runs.
    """
    d = np.asarray(d, float)
    se = d.std(ddof=1) * np.sqrt(1 / len(d) + n_test / n_train)
    half = st.t.ppf(0.5 + level / 2, len(d) - 1) * se
    return d.mean(), d.mean() - half, d.mean() + half


def corrected_t(d, n_train, n_test, null=0.0):
    """t statistic and two-sided p-value with the same corrected variance."""
    d = np.asarray(d, float)
    se = d.std(ddof=1) * np.sqrt(1 / len(d) + n_test / n_train)
    t = (d.mean() - null) / se
    return t, 2 * st.t.sf(abs(t), len(d) - 1)


def bootstrap_diff(a, b, B=10_000, seed=0, level=0.95):
    """Difference of two accuracies on the same items, with a percentile interval.

    The items are drawn again with replacement, the same items for both methods.
    """
    d = np.asarray(a, float) - np.asarray(b, float)
    rng = np.random.default_rng(seed)
    means = np.array([d[rng.integers(len(d), size=len(d))].mean() for _ in range(B)])
    lo, hi = np.quantile(means, [0.5 - level / 2, 0.5 + level / 2])
    return d.mean(), lo, hi


def sign_flip(d, B=10_000, seed=0):
    """Permutation test for paired differences; returns the two-sided p-value.

    If the two methods were interchangeable, each difference could as well have had the
    other sign. All 2**n sign patterns are tried if n <= 14, else B random ones.
    """
    d = np.asarray(d, float)
    n, seen = len(d), abs(d.mean())
    if n <= 14:
        signs = 1 - 2 * ((np.arange(2 ** n)[:, None] >> np.arange(n)) & 1)
        return float(np.mean(np.abs(signs @ d) / n >= seen - 1e-12))
    signs = np.random.default_rng(seed).choice([-1, 1], size=(B, n))
    return float((np.sum(np.abs(signs @ d) / n >= seen - 1e-12) + 1) / (B + 1))


def mcnemar(a, b):
    """Exact McNemar test. Returns (only A right, only B right, two-sided p-value)."""
    a, b = np.asarray(a, bool), np.asarray(b, bool)
    only_a, only_b = int(np.sum(a & ~b)), int(np.sum(~a & b))
    n = only_a + only_b
    p = min(1.0, 2 * st.binom.cdf(min(only_a, only_b), n, 0.5)) if n else 1.0
    return only_a, only_b, float(p)


def effect_size(d):
    """Mean difference divided by the standard deviation of the differences."""
    d = np.asarray(d, float)
    return d.mean() / d.std(ddof=1)


def holm(p):
    """Holm's adjusted p-values: compare each with the chosen level, e.g. 0.05."""
    p = np.asarray(p, float)
    order, m, out, worst = np.argsort(p), len(p), np.empty(len(p)), 0.0
    for rank, i in enumerate(order):
        worst = max(worst, min(1.0, (m - rank) * p[i]))
        out[i] = worst
    return out


def benjamini_hochberg(p):
    """Adjusted p-values that control the false discovery rate."""
    p = np.asarray(p, float)
    order, m, out, best = np.argsort(p), len(p), np.empty(len(p)), 1.0
    for rank in range(m - 1, -1, -1):
        i = order[rank]
        best = min(best, p[i] * m / (rank + 1))
        out[i] = best
    return out


def friedman(scores):
    """Friedman test. `scores` has one row per data set and one column per method.

    Returns (mean ranks, chi-square statistic, p-value); rank 1 is the best method.
    """
    s = np.asarray(scores, float)
    ranks = np.array([st.rankdata(-row) for row in s])
    chi2, p = st.friedmanchisquare(*s.T)
    return ranks.mean(axis=0), float(chi2), float(p)


def critical_difference(k, n, level=0.05):
    """Nemenyi: the smallest significant difference of mean ranks (Demsar, 2006)."""
    q = st.studentized_range.ppf(1 - level, k, np.inf) / np.sqrt(2)
    return q * np.sqrt(k * (k + 1) / (6 * n))


def tost(d, margin, n_train=None, n_test=None):
    """Two one-sided tests: is the true difference inside (-margin, margin)?

    Returns the larger of the two p-values. With n_train and n_test, the variance is
    corrected as in corrected_interval.
    """
    d = np.asarray(d, float)
    extra = n_test / n_train if n_train else 0.0
    se = d.std(ddof=1) * np.sqrt(1 / len(d) + extra)
    low = st.t.sf((d.mean() + margin) / se, len(d) - 1)
    high = st.t.cdf((d.mean() - margin) / se, len(d) - 1)
    return float(max(low, high))


def power_mcnemar(n, only_a, only_b, level=0.05, sims=4000, seed=0):
    """Power of the exact McNemar test with n test items, by simulation.

    only_a and only_b are the assumed proportions of items that only A, or only B,
    answers correctly; the true difference in accuracy is only_a - only_b.
    """
    rng = np.random.default_rng(seed)
    counts = rng.multinomial(n, [only_a, only_b, 1 - only_a - only_b], size=sims)
    m, k = counts[:, 0] + counts[:, 1], np.minimum(counts[:, 0], counts[:, 1])
    p = np.minimum(1.0, 2 * st.binom.cdf(k, m, 0.5))
    return float(np.mean(p <= level))


def best_of(scores, k):
    """Expected best of k values drawn from `scores` with replacement."""
    s = np.sort(np.asarray(scores, float))
    cdf = np.arange(1, len(s) + 1) / len(s)
    return float(np.sum(s * (cdf ** k - (cdf - 1 / len(s)) ** k)))
