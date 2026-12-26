"""test_expr.py: tests of expr.py (Session 7)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check_eq, raises, report  # noqa: E402
from expr import check_brackets, eval_postfix, to_postfix, ExprError  # noqa: E402

cases = {"a[i] = f(b[j], {c})": None, "": None, "(]": 1, "x)": 1, "{[()()]": 0, "((a) (b": 5, "{ [ ( ] ) }": 6}
check_eq({s: check_brackets(s) for s in cases}, cases, "check_brackets (the same cases as test_expr.c)")

values = {"3 4 + 2 *": 14, "5 1 2 + 4 * + 3 -": 14, "2 3 2 ^ ^": 512, "7 2 /": 3, "0 7 - 2 /": -3, "42": 42}
check_eq({s: eval_postfix(s) for s in values}, values, "eval_postfix")
for bad in ("1 +", "", "1 2", "1 0 /", "1 x +"):
    raises(ExprError, eval_postfix, bad)
st = {}
eval_postfix("1 2 3 4 + + +", st)
check_eq(st["depth"], 4, "depth of the stack")

forms = {"3 + 4 * 2": "3 4 2 * +", "(3 + 4) * 2": "3 4 + 2 *", "10 - 4 - 3": "10 4 - 3 -", "2 ^ 3 ^ 2": "2 3 2 ^ ^",
         "5 + ((1 + 2) * 4) - 3": "5 1 2 + 4 * + 3 -", "((7))": "7"}
check_eq({s: to_postfix(s) for s in forms}, forms, "to_postfix")
raises(ExprError, to_postfix, "(1 + 2")
raises(ExprError, to_postfix, "1 + 2)")
check_eq(eval_postfix(to_postfix("2 * (3 + 4) ^ 2 - 100 / 7")), 84, "convert, then evaluate")
report("test_expr.py")
