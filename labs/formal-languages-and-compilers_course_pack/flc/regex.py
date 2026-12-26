"""Regular expressions: a parser, Thompson's construction, state elimination (from an automaton back to an
expression), and two ways of matching (simulating the NFA, and backtracking as many practical engines do).

Syntax (Lecture 4): r|s (union), rs (concatenation), r* r+ r? (star, one or more, optional), parentheses,
character classes [a-z0-9_] and [^...] (negated, within the alphabet given to the parser), the escapes \\n \\t \\s
\\d \\w and \\x for any special character x, ε for the empty string and ∅ for the empty language. Precedence: star
binds tightest, then concatenation, then union.
"""
import string

from .fa import NFA, DFA, EPS

PRINTABLE = "".join(c for c in string.printable if c not in "\x0b\x0c\r")   # letters, digits, punctuation, space, \t, \n
SPECIAL = set("|*+?()[]\\ε∅")


# ---------------------------------------------------------------------- the syntax tree
class Re:
    prec = 3

    def __or__(self, other):
        return Alt(self, other)

    def __add__(self, other):
        return Cat(self, other)


class Empty(Re):
    def __str__(self):
        return "∅"


class Eps(Re):
    def __str__(self):
        return "ε"


class Sym(Re):
    def __init__(self, c):
        self.c = c

    def __str__(self):
        return {"\n": "\\n", "\t": "\\t", " ": "\\s"}.get(self.c, "\\" + self.c if self.c in SPECIAL else self.c)


class Class(Re):
    def __init__(self, chars, text=None):
        self.chars, self.text = frozenset(chars), text

    def __str__(self):
        return self.text or "[" + "".join(sorted(self.chars)) + "]"


class Cat(Re):
    prec = 2

    def __init__(self, a, b):
        self.a, self.b = a, b

    def __str__(self):
        return _wrap(self.a, 2) + _wrap(self.b, 2)


class Alt(Re):
    prec = 1

    def __init__(self, a, b):
        self.a, self.b = a, b

    def __str__(self):
        return _wrap(self.a, 1) + "|" + _wrap(self.b, 1)


class Star(Re):
    def __init__(self, a, op="*"):
        self.a, self.op = a, op

    def __str__(self):
        return _wrap(self.a, 3) + self.op


def _wrap(r, prec):
    s = str(r)
    if r.prec < prec or (isinstance(r, Star) and prec == 3):
        return "(" + s + ")"
    return s


# ---------------------------------------------------------------------- the parser
class RegexError(ValueError):
    pass


def parse(text, alphabet=PRINTABLE):
    """Parse a regular expression into its syntax tree. alphabet is used for negated classes and \\w, \\d, \\s."""
    p = _Parser(text, alphabet)
    r = p.union()
    if p.i != len(text):
        raise RegexError(f"unexpected {text[p.i]!r} at position {p.i}")
    return r


class _Parser:
    def __init__(self, text, alphabet):
        self.t, self.i, self.alphabet = text, 0, alphabet

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def union(self):
        r = self.concat()
        while self.peek() == "|":
            self.i += 1
            r = Alt(r, self.concat())
        return r

    def concat(self):
        parts = []
        while self.peek() is not None and self.peek() not in "|)":
            parts.append(self.postfix())
        if not parts:
            return Eps()
        r = parts[0]
        for s in parts[1:]:
            r = Cat(r, s)
        return r

    def postfix(self):
        r = self.atom()
        while self.peek() in ("*", "+", "?"):
            r = Star(r, self.peek())
            self.i += 1
        return r

    def atom(self):
        c = self.peek()
        if c == "(":
            self.i += 1
            r = self.union()
            if self.peek() != ")":
                raise RegexError(f"missing ) at position {self.i}")
            self.i += 1
            return r
        if c == "[":
            return self.klass()
        if c == "\\":
            return self.escape()
        if c in ("*", "+", "?"):
            raise RegexError(f"nothing to repeat at position {self.i}")
        self.i += 1
        if c == "ε":
            return Eps()
        if c == "∅":
            return Empty()
        return Sym(c)

    def escape(self):
        self.i += 1
        c = self.peek()
        if c is None:
            raise RegexError("trailing backslash")
        self.i += 1
        if c == "n":
            return Sym("\n")
        if c == "t":
            return Sym("\t")
        if c == "s":
            return Class(" \t\n", "\\s")
        if c == "d":
            return Class(string.digits, "\\d")
        if c == "w":
            return Class(string.ascii_letters + string.digits + "_", "\\w")
        return Sym(c)

    def klass(self):
        start = self.i
        self.i += 1
        neg = self.peek() == "^"
        if neg:
            self.i += 1
        chars = set()
        while self.peek() != "]":
            if self.peek() is None:
                raise RegexError(f"missing ] for the class at position {start}")
            c = self.peek()
            if c == "\\":
                self.i += 1
                e = self.peek()
                c = {"n": "\n", "t": "\t", "s": " "}.get(e, e)
            self.i += 1
            if self.peek() == "-" and self.i + 1 < len(self.t) and self.t[self.i + 1] != "]":
                hi = self.t[self.i + 1]
                self.i += 2
                chars |= {chr(k) for k in range(ord(c), ord(hi) + 1)}
            else:
                chars.add(c)
        self.i += 1
        if neg:
            chars = set(self.alphabet) - chars
        return Class(chars, self.t[start:self.i])


# ---------------------------------------------------------------------- Thompson's construction
class Thompson:
    """Builds NFAs with epsilon moves; states are numbered in the order they are made."""

    def __init__(self):
        self.n, self.delta = 0, {}

    def new(self):
        self.n += 1
        return self.n - 1

    def edge(self, q, a, p):
        self.delta.setdefault((q, a), set()).add(p)

    def build(self, r):
        """Return (start, accept) of an NFA fragment for r: one start state, one accepting state."""
        if isinstance(r, Empty):
            return self.new(), self.new()
        if isinstance(r, Eps):
            s, f = self.new(), self.new()
            self.edge(s, EPS, f)
            return s, f
        if isinstance(r, Sym):
            s, f = self.new(), self.new()
            self.edge(s, r.c, f)
            return s, f
        if isinstance(r, Class):
            s, f = self.new(), self.new()
            for c in r.chars:
                self.edge(s, c, f)
            return s, f
        if isinstance(r, Cat):
            s1, f1 = self.build(r.a)
            s2, f2 = self.build(r.b)
            self.edge(f1, EPS, s2)
            return s1, f2
        if isinstance(r, Alt):
            s = self.new()
            s1, f1 = self.build(r.a)
            s2, f2 = self.build(r.b)
            f = self.new()
            self.edge(s, EPS, s1); self.edge(s, EPS, s2)
            self.edge(f1, EPS, f); self.edge(f2, EPS, f)
            return s, f
        if isinstance(r, Star):
            if r.op == "+":                     # r+ = r r*
                return self.build(Cat(r.a, Star(r.a)))
            if r.op == "?":                     # r? = r | ε
                return self.build(Alt(r.a, Eps()))
            s = self.new()
            s1, f1 = self.build(r.a)
            f = self.new()
            self.edge(s, EPS, s1); self.edge(s, EPS, f)
            self.edge(f1, EPS, s1); self.edge(f1, EPS, f)
            return s, f
        raise TypeError(r)


def symbols(r):
    """The set of input symbols that occur in r."""
    if isinstance(r, Sym):
        return {r.c}
    if isinstance(r, Class):
        return set(r.chars)
    if isinstance(r, (Cat, Alt)):
        return symbols(r.a) | symbols(r.b)
    if isinstance(r, Star):
        return symbols(r.a)
    return set()


def to_nfa(r, alphabet=None):
    """Thompson's NFA for a regular expression (a string or a syntax tree)."""
    if isinstance(r, str):
        r = parse(r)
    t = Thompson()
    s, f = t.build(r)
    alph = sorted(alphabet if alphabet is not None else symbols(r))
    return NFA(range(t.n), alph, t.delta, s, {f})


def to_dfa(r, alphabet=None):
    """The minimal DFA of a regular expression: Thompson, subset construction, minimisation; states 0, 1, ..."""
    return to_nfa(r, alphabet).to_dfa().minimize()[0]


def matches(r, w):
    """True if the whole of w is in L(r), by simulating Thompson's NFA (time O(|w| x states))."""
    return to_nfa(r, set(w) | symbols(parse(r) if isinstance(r, str) else r)).accepts(w)


# ---------------------------------------------------------------------- backtracking, as many engines match
def backtrack_match(r, w, limit=10 ** 7):
    """Match the whole of w against r by backtracking (the method of many practical engines).
    Returns (matched, steps), where steps counts the attempts to match a node at a position; stops at limit."""
    if isinstance(r, str):
        r = parse(r)
    steps = [0]

    class Limit(Exception):
        pass

    def m(node, i, k):
        """Try to match node at position i, then call the continuation k(j); True if the whole match succeeds."""
        steps[0] += 1
        if steps[0] > limit:
            raise Limit
        if isinstance(node, Eps):
            return k(i)
        if isinstance(node, Empty):
            return False
        if isinstance(node, Sym):
            return i < len(w) and w[i] == node.c and k(i + 1)
        if isinstance(node, Class):
            return i < len(w) and w[i] in node.chars and k(i + 1)
        if isinstance(node, Cat):
            return m(node.a, i, lambda j: m(node.b, j, k))
        if isinstance(node, Alt):
            return m(node.a, i, k) or m(node.b, i, k)
        if isinstance(node, Star):
            if node.op == "?":
                return m(node.a, i, k) or k(i)
            if node.op == "+":
                return m(node.a, i, lambda j: m(Star(node.a), j, k))
            # greedy star: try one more copy first (only if it consumes input), then stop
            return m(node.a, i, lambda j: j > i and m(node, j, k)) or k(i)
        raise TypeError(node)
    try:
        ok = m(r, 0, lambda j: j == len(w))
    except Limit:
        return None, steps[0]
    except RecursionError:
        return None, steps[0]
    return ok, steps[0]


def nfa_steps(r, w):
    """(matched, steps) for the NFA simulation: steps counts the (state, symbol) moves examined."""
    if isinstance(r, str):
        r = parse(r)
    n = to_nfa(r, set(w) | symbols(r))
    S, steps = n.eclose({n.start}), 0
    for a in w:
        steps += len(S)
        S = n.eclose(n.move(S, a))
    return bool(S & n.accept), steps


# ---------------------------------------------------------------------- state elimination
def _alt(a, b):
    if a is None:
        return b
    if b is None:
        return a
    if str(a) == str(b):
        return a
    return Alt(a, b)


def _cat(a, b):
    if isinstance(a, Eps):
        return b
    if isinstance(b, Eps):
        return a
    return Cat(a, b)


def _star(a):
    if a is None or isinstance(a, Eps):
        return Eps()
    if isinstance(a, Star) and a.op == "*":
        return a
    return Star(a)


def from_dfa(d, order=None, trace=None):
    """A regular expression for the language of an automaton (DFA or NFA without epsilon moves), by state
    elimination on a generalised NFA with a new start and a new accepting state. order: the states to eliminate,
    in order (default: the automaton's order). trace receives (state, expression from start to end so far)."""
    S, F = "S", "F"
    R = {}

    def add(q, p, r):
        R[(q, p)] = _alt(R.get((q, p)), r)
    if isinstance(d, DFA):
        for (q, a), p in d.delta.items():
            add(q, p, Sym(a))
    else:
        for (q, a), ps in d.delta.items():
            for p in ps:
                add(q, p, Sym(a) if a != EPS else Eps())
    add(S, d.start, Eps())
    for q in d.accept:
        add(q, F, Eps())
    states = list(order) if order is not None else [q for q in d.states]
    for k in states:
        loop = R.pop((k, k), None)
        ins = [(q, r) for (q, p), r in R.items() if p == k and q != k]
        outs = [(p, r) for (q, p), r in R.items() if q == k and p != k]
        for q, r1 in ins:
            for p, r2 in outs:
                add(q, p, _cat(_cat(r1, _star(loop)), r2))
        for q, _ in ins:
            R.pop((q, k), None)
        for p, _ in outs:
            R.pop((k, p), None)
        if trace is not None:
            trace.append((k, str(R.get((S, F), Empty()))))
    return R.get((S, F), Empty())
