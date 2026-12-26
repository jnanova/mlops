"""rejects.py (Lab 2): do the constraints of the schema food refuse the products that the release rejected?

The release kept 10,600 products and rejected 596, each because it broke one or more of four rules of quality
(release.rejects lists them: 668 broken rules). The schema food states the same rules as CHECK constraints
(step 2.3). Here each rejected product is offered to the table product, one at a time, and the constraint that
PostgreSQL names in its error is recorded.

    try_rejected(conn)   {code: name of the constraint that refused it, or None if it was accepted} (step 2.9)
    agreement(conn, got) how the refusals compare with the rules of release.rejects (given)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdb  # noqa: E402

COLUMNS = ["code", "product_name", "nova_group", "nutriscore_grade", "energy_kcal", "fat", "saturated_fat",
           "trans_fat", "carbohydrates", "sugars", "added_sugars", "fibre", "protein", "salt"]


def rejected_rows(conn):
    """Given: the rejected products, with the columns of COLUMNS, in the order of their code."""
    return labdb.rows(conn, "SELECT %s FROM release.rejected ORDER BY code" % ", ".join(COLUMNS))


def try_rejected(conn):
    """Offer each rejected product to food.product: an INSERT of the columns of COLUMNS, with energy_source 'kcal',
    energy_mismatch, barcode_valid and possible_duplicate false, and created = last_modified = now(), so that only
    the rules can refuse it. Run each INSERT inside a savepoint (labdb.sqlstate does it), so that one refusal does
    not end the transaction, and roll back at the end: nothing is kept. Return {code: constraint name or None}."""
    # TODO 2.9: Offer each rejected product to the table, inside a savepoint
    raise NotImplementedError("TODO 2.9")


def agreement(conn, got):
    """Given: (refused, by_a_rule_of_the_product, accepted): how many products were refused, how many by a constraint
    named after one of the rules that the release found the product breaks, and how many were accepted."""
    rules = {}
    for code, rule in labdb.rows(conn, "SELECT code, rule FROM release.rejects"):
        rules.setdefault(code, set()).add("rule_" + rule)
    refused = [c for c, k in got.items() if k is not None]
    right = [c for c in refused if got[c] in rules.get(c, set())]
    return len(refused), len(right), sum(1 for k in got.values() if k is None)
