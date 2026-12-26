"""expr.py: matching brackets, evaluating postfix expressions and the shunting-yard algorithm, in Python
(Session 7), as in expr.c. A Python list is the stack: append pushes and pop pops, both in constant time. Numbers are
Python integers; '/' truncates towards zero, as in C, so that the two programs give the same values."""

FEW, MANY, DIV0, TOKEN, PAREN = "too few operands", "too many operands", "division by zero", "bad token", \
    "unmatched parenthesis"


class ExprError(Exception):
    """An error in an expression; its argument is one of the messages above."""


def check_brackets(s):
    """None if every bracket matches; otherwise the index of the first bracket in error (as in expr.c)."""
    # TODO 7.7: Push the index of each opening bracket; at a closing bracket pop and compare; check what is left
    return None


def apply(op, a, b):
    if op == "+":
        return a + b
    if op == "-":
        return a - b
    if op == "*":
        return a * b
    if op == "/":
        if b == 0:
            raise ExprError(DIV0)
        q = abs(a) // abs(b)
        return -q if (a < 0) != (b < 0) else q
    if b < 0:
        raise ExprError(DIV0)
    return a ** b


def eval_postfix(s, stats=None):
    """The value of a postfix expression such as "3 4 + 2 *"; raises ExprError. stats["depth"] gets the largest
    number of values on the stack."""
    stack, depth = [], 0
    for tok in s.split():
        if tok.isdigit():
            stack.append(int(tok))
        elif tok in ("+", "-", "*", "/", "^"):
            # TODO 7.8: Pop the right operand, then the left one; push the result of the operator
            raise NotImplementedError("TODO 7.8")
        else:
            raise ExprError(TOKEN)
        depth = max(depth, len(stack))
    if stats is not None:
        stats["depth"] = depth
    if not stack:
        raise ExprError(FEW)
    if len(stack) > 1:
        raise ExprError(MANY)
    return stack[0]


PREC = {"+": 1, "-": 1, "*": 2, "/": 2, "^": 3}


def tokens(s):
    """The numbers, operators and parentheses of s, in order."""
    out, i = [], 0
    while i < len(s):
        if s[i].isdigit():
            j = i
            while j < len(s) and s[j].isdigit():
                j += 1
            out.append(s[i:j])
            i = j
        elif s[i] != " ":
            out.append(s[i])
            i += 1
        else:
            i += 1
    return out


def to_postfix(s):
    """The postfix form of the infix expression s, tokens separated by one space; raises ExprError."""
    out, ops = [], []
    for tok in tokens(s):
        if tok.isdigit():
            out.append(tok)
        elif tok in PREC:
            # TODO 7.9: Pop to the output every operator that must be done first, then push this one
            pass
        elif tok == "(":
            ops.append(tok)
        elif tok == ")":
            # TODO 7.10: Pop operators to the output down to the matching "(", which is dropped
            raise NotImplementedError("TODO 7.10")
        else:
            raise ExprError(TOKEN)
    while ops:
        if ops[-1] == "(":
            raise ExprError(PAREN)
        out.append(ops.pop())
    return " ".join(out)
