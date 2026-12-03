# T32 demonstration: how many customers does an A/B test of two offers need?
# Two proportions (the share of customers who accept the offer), a two-sided test at the 5% level.
# Run with the Lab 3 environment: python t32_sample_size.py
import numpy as np
from scipy.stats import norm


def n_per_group(p1, p2, alpha=0.05, power=0.80):
    """Customers needed in EACH group to detect the difference between p1 and p2 (normal approximation)."""
    z_a = norm.ppf(1 - alpha / 2)          # 1.960 for alpha = 0.05
    z_b = norm.ppf(power)                  # 0.842 for power = 0.80
    p_mean = (p1 + p2) / 2
    top = z_a * np.sqrt(2 * p_mean * (1 - p_mean)) + z_b * np.sqrt(p1 * (1 - p1) + p2 * (1 - p2))
    return int(np.ceil(top ** 2 / (p1 - p2) ** 2))


print(f"z for alpha = 0.05 (two-sided): {norm.ppf(0.975):.4f}; z for power = 0.80: {norm.ppf(0.80):.4f}")
print("Part 1: the old offer is accepted by 5% of the customers. Customers needed in each group:")
for p2 in [0.055, 0.06, 0.07, 0.08, 0.10]:
    print(f"  new offer {p2:.1%}: difference {p2 - 0.05:.1%} -> {n_per_group(0.05, p2):6d} per group")
print(f"  with power 0.90 instead of 0.80, for 5% against 6%: {n_per_group(0.05, 0.06, power=0.90)} per group")

# Part 2: check by simulation that about 80% of such experiments find the difference.
rng = np.random.default_rng(42)
n = n_per_group(0.05, 0.06)
runs = 10000
a = rng.binomial(n, 0.05, size=runs)        # customers who accept in group A, in each simulated experiment
b = rng.binomial(n, 0.06, size=runs)        # customers who accept in group B
pooled = (a + b) / (2 * n)
z = (b / n - a / n) / np.sqrt(pooled * (1 - pooled) * 2 / n)
p_values = 2 * (1 - norm.cdf(np.abs(z)))
print(f"Part 2: {runs} simulated experiments with {n} customers per group (true rates 5% and 6%):")
print(f"  share of experiments with p-value below 0.05: {np.mean(p_values < 0.05):.3f}")
a0 = rng.binomial(n, 0.05, size=runs)       # and when there is NO difference (both 5%)
b0 = rng.binomial(n, 0.05, size=runs)
pooled0 = (a0 + b0) / (2 * n)
z0 = (b0 / n - a0 / n) / np.sqrt(pooled0 * (1 - pooled0) * 2 / n)
print(f"  with no real difference, share with p-value below 0.05: {np.mean(2 * (1 - norm.cdf(np.abs(z0))) < 0.05):.3f}")
