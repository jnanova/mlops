# T33 demonstration: a multi-armed bandit (epsilon-greedy) against a fixed equal split, for three offers.
# Each customer gets one offer; the offer is accepted with a probability that the bank does not know.
# Run with the Lab 3 environment: python t33_bandit.py
import numpy as np

CUSTOMERS = 30000
EPSILON = 0.10            # share of customers who get a random offer (exploration)


def run(rates_before, rates_after, strategy, forget=1.0, seed=42):
    """Give an offer to each customer, one after the other. The true acceptance rates change from
    rates_before to rates_after at the middle. Returns the accepted offers and how often each offer was used."""
    rng = np.random.default_rng(seed)
    shown = np.zeros(3)                   # how often each offer was shown (with forgetting: a weighted count)
    accepted = np.zeros(3)                # how often it was accepted (weighted in the same way)
    used = np.zeros(3, dtype=int)
    total = 0
    for c in range(CUSTOMERS):
        rates = rates_before if c < CUSTOMERS // 2 else rates_after
        if strategy == "equal split":
            arm = c % 3                                       # offers A, B, C in turn: one third each
        elif rng.random() < EPSILON or shown.min() == 0:
            arm = int(rng.integers(3))                        # exploration: a random offer
        else:
            arm = int(np.argmax(accepted / shown))            # exploitation: the best rate so far
        yes = rng.random() < rates[arm]
        shown *= forget                                       # forgetting: older customers count less
        accepted *= forget
        shown[arm] += 1
        accepted[arm] += yes
        used[arm] += 1
        total += yes
    return total, used


for title, before, after in [("Scenario 1: the rates stay 5%, 6% and 7%", [0.05, 0.06, 0.07], [0.05, 0.06, 0.07]),
                             ("Scenario 2: at the middle, offer A rises to 9%", [0.05, 0.06, 0.07], [0.09, 0.06, 0.07])]:
    print(title)
    for name, strategy, forget in [("equal split (A/B/C test)", "equal split", 1.0),
                                   ("epsilon-greedy, no forgetting", "bandit", 1.0),
                                   ("epsilon-greedy, forgetting", "bandit", 0.999)]:
        total, used = run(before, after, strategy, forget)
        print(f"  {name:30s} accepted {total:5d} ({total / CUSTOMERS:.2%}); offers A/B/C used {used[0]}/{used[1]}/{used[2]}")
