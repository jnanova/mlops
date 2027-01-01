"""What flexible analysis does when there is nothing to find.

Both functions simulate studies in which the two methods are equally good, and count
how often the analyst nevertheless reports a difference at the chosen level. A fair test
does so in 5% of the studies.
"""
import numpy as np
from scipy import stats as st


def forks(k, related=0.5, runs=20, studies=4000, level=0.05, seed=0):
    """The analyst tries k analyses and reports the study if any gives p <= level.

    The k analyses look at the same runs, so their results are correlated; `related`
    is that correlation (0: k separate experiments, 1: the same analysis k times).
    """
    rng = np.random.default_rng(seed)
    shared = rng.normal(size=(studies, 1, runs))
    own = rng.normal(size=(studies, k, runs))
    d = np.sqrt(related) * shared + np.sqrt(1 - related) * own
    t = d.mean(axis=2) / (d.std(axis=2, ddof=1) / np.sqrt(runs))
    p = 2 * st.t.sf(np.abs(t), runs - 1)
    return float(np.mean(p.min(axis=1) <= level))


def peeking(first=5, last=50, step=5, studies=4000, level=0.05, seed=0):
    """The analyst tests after `first` runs and again after every `step` more runs,
    and stops as soon as p <= level."""
    rng = np.random.default_rng(seed)
    d = rng.normal(size=(studies, last))
    found = np.zeros(studies, bool)
    for n in range(first, last + 1, step):
        x = d[:, :n]
        t = x.mean(axis=1) / (x.std(axis=1, ddof=1) / np.sqrt(n))
        found |= 2 * st.t.sf(np.abs(t), n - 1) <= level
    return float(found.mean())
