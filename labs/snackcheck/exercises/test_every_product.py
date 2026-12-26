"""A test that a team rewarded for coverage might write (Lecture 43): it runs decide()
on every product, under both policies, with and without a guessed kind, and checks
nothing.

    python3 -m coverage run -m pytest -q exercises/test_every_product.py
    python3 tools/mutate.py src/snackcheck/policy.py exercises/test_every_product.py
"""

from snackcheck.data import load_products
from snackcheck.model import Kind
from snackcheck.policy import POLICY_V1, POLICY_V2, decide


def test_every_product() -> None:
    for p in load_products():
        for policy in (POLICY_V1, POLICY_V2):
            decide(p, policy)
            decide(p, policy, lambda name: (Kind.DRINK, 0.95))
            decide(p, policy, lambda name: (Kind.FOOD, 0.6))
