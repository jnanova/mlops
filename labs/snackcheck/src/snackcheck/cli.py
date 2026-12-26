"""The command line:

python -m snackcheck check CODE [--policy 1|2] [--guess]
python -m snackcheck report [--policy 1|2] [--guess]
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

from snackcheck import __version__
from snackcheck.catalogue import CsvCatalogue
from snackcheck.data import data_path
from snackcheck.policy import POLICY_V1, POLICY_V2, Guess, decide
from snackcheck.report import format_summary, summary

POLICIES = {"1": POLICY_V1, "2": POLICY_V2}


def _guesser(cat: CsvCatalogue) -> Guess:
    from snackcheck.kind_model import KindModel, labelled

    return KindModel.train(labelled(list(cat))).guess


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        prog="snackcheck", description="Which snacks may a school canteen sell?"
    )
    ap.add_argument("--version", action="version", version=f"snackcheck {__version__}")
    sub = ap.add_subparsers(dest="command", required=True)
    c = sub.add_parser("check", help="the verdict on one product")
    c.add_argument("code")
    r = sub.add_parser("report", help="how many products get each verdict")
    for p in (c, r):
        p.add_argument("--policy", choices=sorted(POLICIES), default="1")
        p.add_argument(
            "--guess",
            action="store_true",
            help="guess the kind of products that do not give it",
        )
    args = ap.parse_args(argv)
    cat = CsvCatalogue(data_path())
    policy = POLICIES[args.policy]
    guess = _guesser(cat) if args.guess else None
    if args.command == "check":
        product = cat.get(args.code)
        if product is None:
            print(f"no product with code {args.code}", file=sys.stderr)
            return 2
        d = decide(product, policy, guess)
        kind = (
            "unknown"
            if d.kind is None
            else d.kind.value + (" (guessed)" if d.kind_guessed else "")
        )
        print(f"{product.name} [{product.code}], {kind}: {d.verdict.value.upper()}")
        for reason in d.reasons:
            print("  -", reason)
        for w in d.warnings:
            print("  warning:", w)
        return 0
    print(format_summary(summary(decide(p, policy, guess) for p in cat)))
    return 0
