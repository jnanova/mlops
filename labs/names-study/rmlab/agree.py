"""Agreement between raters who put the same items into categories."""
from collections import Counter

import numpy as np


def percent(x, y):
    """The share of items on which two raters agree."""
    return float(np.mean([a == b for a, b in zip(x, y, strict=True)]))


def cohen_kappa(x, y):
    """Cohen's kappa: agreement above chance, as a share of the possible excess."""
    n, observed = len(x), percent(x, y)
    cx, cy = Counter(x), Counter(y)
    chance = sum(cx[c] * cy[c] for c in set(cx) | set(cy)) / n ** 2
    return (observed - chance) / (1 - chance)


def fleiss_kappa(table):
    """Fleiss' kappa. Row i, column j: how many raters put item i into category j."""
    t = np.asarray(table, float)
    m = t.sum(axis=1)[0]                         # raters per item, the same for all
    per_item = (np.sum(t ** 2, axis=1) - m) / (m * (m - 1))
    chance = np.sum((t.sum(axis=0) / t.sum()) ** 2)
    return float((per_item.mean() - chance) / (1 - chance))


def krippendorff_alpha(ratings):
    """Krippendorff's alpha for categories; None marks a missing rating.

    `ratings` has one row per item and one column per rater. Items with fewer than two
    ratings do not count.
    """
    pairs = Counter()                            # (category, category) -> weight
    for row in ratings:
        values = [v for v in row if v is not None]
        for i, a in enumerate(values):
            for j, b in enumerate(values):
                if i != j:
                    pairs[a, b] += 1 / (len(values) - 1)
    total = Counter()
    for (a, _), w in pairs.items():
        total[a] += w
    n = sum(total.values())
    observed = sum(w for (a, b), w in pairs.items() if a != b) / n
    expected = 1 - sum(c * (c - 1) for c in total.values()) / (n * (n - 1))
    return float(1 - observed / expected)


def bootstrap_kappa(x, y, B=2000, seed=0, level=0.95):
    """Kappa of two raters with a percentile interval over the items."""
    rng = np.random.default_rng(seed)
    x, y = np.asarray(x), np.asarray(y)
    ks = []
    for _ in range(B):
        i = rng.integers(len(x), size=len(x))
        if len(set(x[i]) | set(y[i])) > 1:
            ks.append(cohen_kappa(list(x[i]), list(y[i])))
    lo, hi = np.quantile(ks, [0.5 - level / 2, 0.5 + level / 2])
    return cohen_kappa(list(x), list(y)), float(lo), float(hi)
