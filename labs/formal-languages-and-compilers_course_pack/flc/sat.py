"""Satisfiability (Unit 4): formulas in conjunctive normal form, a verifier, brute force, the DPLL procedure with
unit propagation, 2SAT by the implication graph, the reduction from CNF to 3CNF, the Tseitin transformation of
circuits, random 3CNF formulas, and finding an assignment with a decision procedure (self-reducibility).

A formula is a list of clauses; a clause is a list of non-zero integers, k for the variable x_k and -k for its
negation (the DIMACS convention). An assignment is a dict {k: True/False}.
"""
import itertools
import random


def variables(cnf):
    return sorted({abs(l) for c in cnf for l in c})


def show(cnf, names=None):
    """A formula as text: (x1 ∨ ¬x2) ∧ (x2 ∨ x3)."""
    def lit(l):
        v = names[abs(l)] if names else f"x{abs(l)}"
        return ("¬" if l < 0 else "") + v
    return " ∧ ".join("(" + " ∨ ".join(lit(l) for l in c) + ")" for c in cnf) if cnf else "(empty formula: true)"


def satisfies(cnf, a):
    """The verifier: True if the assignment a makes every clause true (time linear in the formula)."""
    return all(any(a.get(abs(l)) == (l > 0) for l in c) for c in cnf)


def brute_force(cnf):
    """Try all 2^n assignments in order. Returns (assignment or None, number tried)."""
    vs = variables(cnf)
    for k, bits in enumerate(itertools.product([False, True], repeat=len(vs)), 1):
        a = dict(zip(vs, bits))
        if satisfies(cnf, a):
            return a, k
    return None, 2 ** len(vs)


def dpll(cnf, stats=None):
    """The DPLL procedure: unit propagation, pure literals, then branch on a variable of a shortest clause.
    Returns a satisfying assignment or None. stats (a dict) receives the numbers of decisions and of unit
    propagations."""
    if stats is None:
        stats = {}
    stats.setdefault("decisions", 0)
    stats.setdefault("propagations", 0)

    def simplify(cl, l):
        out = []
        for c in cl:
            if l in c:
                continue
            if -l in c:
                c = [x for x in c if x != -l]
                if not c:
                    return None
            out.append(c)
        return out

    def solve(cl, a):
        while True:
            units = [c[0] for c in cl if len(c) == 1]
            if not units:
                break
            l = units[0]
            stats["propagations"] += 1
            a = {**a, abs(l): l > 0}
            cl = simplify(cl, l)
            if cl is None:
                return None
        lits = {l for c in cl for l in c}
        for l in sorted(lits, key=abs):
            if -l not in lits:                       # a pure literal: setting it true cannot hurt
                a = {**a, abs(l): l > 0}
                cl = simplify(cl, l)
        if not cl:
            return a
        c = min(cl, key=len)
        l = c[0]
        for choice in (l, -l):
            stats["decisions"] += 1
            r = simplify(cl, choice)
            if r is not None:
                res = solve(r, {**a, abs(choice): choice > 0})
                if res is not None:
                    return res
        return None
    a = solve([list(c) for c in cnf], {})
    if a is not None:
        for v in variables(cnf):
            a.setdefault(v, False)
    return a


def random_3cnf(n, m, seed=0):
    """m random clauses of three different variables among x1..xn, each negated with probability 1/2."""
    rng = random.Random(seed)
    out = []
    for _ in range(m):
        vs = rng.sample(range(1, n + 1), 3)
        out.append([v if rng.random() < 0.5 else -v for v in vs])
    return out


def to_3cnf(cnf):
    """The reduction from CNF-SAT to 3SAT of Lecture 32: a clause (l1 ∨ ... ∨ lk) with k > 3 becomes
    (l1 ∨ l2 ∨ z1) ∧ (¬z1 ∨ l3 ∨ z2) ∧ ... ∧ (¬z_{k-3} ∨ l_{k-1} ∨ lk) with new variables z; shorter clauses
    repeat a literal to have exactly three. Returns (formula, number of the first new variable)."""
    nxt = max(variables(cnf), default=0) + 1
    first = nxt
    out = []
    for c in cnf:
        c = list(c)
        if len(c) <= 3:
            out.append((c * 3)[:3] if len(c) < 3 else c)
            continue
        out.append([c[0], c[1], nxt])
        for l in c[2:-2]:
            out.append([-nxt, l, nxt + 1])
            nxt += 1
        out.append([-nxt, c[-2], c[-1]])
        nxt += 1
    return out, first


def two_sat(cnf):
    """2SAT in linear time: the implication graph (¬a → b and ¬b → a for each clause (a ∨ b)) and its strongly
    connected components. Returns an assignment, or None if some x and ¬x share a component."""
    vs = variables(cnf)
    g = {}
    for c in cnf:
        a, b = (c[0], c[0]) if len(c) == 1 else c
        g.setdefault(-a, []).append(b)
        g.setdefault(-b, []).append(a)
    nodes = [v for x in vs for v in (x, -x)]
    index, low, comp, stack, on, order = {}, {}, {}, [], set(), [0]
    count = [0]

    def strong(v):                                    # Tarjan's algorithm
        index[v] = low[v] = order[0]
        order[0] += 1
        stack.append(v)
        on.add(v)
        for w in g.get(v, []):
            if w not in index:
                strong(w)
                low[v] = min(low[v], low[w])
            elif w in on:
                low[v] = min(low[v], index[w])
        if low[v] == index[v]:
            while True:
                w = stack.pop()
                on.discard(w)
                comp[w] = count[0]
                if w == v:
                    break
            count[0] += 1
    for v in nodes:
        if v not in index:
            strong(v)
    if any(comp[x] == comp[-x] for x in vs):
        return None
    # Tarjan numbers components in reverse topological order: take x true if its component comes first
    return {x: comp[x] < comp[-x] for x in vs}


def tseitin(gates, output):
    """The Tseitin transformation of a circuit: gates is a list of (name, op, inputs) with op in 'and', 'or', 'not'
    and inputs naming earlier gates or input variables (strings). Returns (cnf, names) where every wire has a
    variable and the CNF is satisfiable exactly when some input makes the output true; its size is linear."""
    num, names = {}, {}

    def v(w):
        if w not in num:
            num[w] = len(num) + 1
            names[num[w]] = w
        return num[w]
    cnf = []
    for name, op, ins in gates:
        g = v(name)
        xs = [v(i) for i in ins]
        if op == "not":
            cnf += [[-g, -xs[0]], [g, xs[0]]]
        elif op == "and":
            cnf += [[-g, x] for x in xs] + [[g] + [-x for x in xs]]
        elif op == "or":
            cnf += [[g, -x] for x in xs] + [[-g] + xs]
        else:
            raise ValueError(op)
    cnf.append([v(output)])
    return cnf, names


def find_with_decider(cnf, decide):
    """Self-reducibility (Lecture 34): find a satisfying assignment with n + 1 calls to a procedure that only
    answers yes or no. Fix x1 = True; if the rest is still satisfiable keep it, else fix x1 = False; and so on.
    Returns (assignment or None, number of calls)."""
    calls = 1
    if not decide(cnf):
        return None, calls
    a = {}
    cur = [list(c) for c in cnf]
    for x in variables(cnf):
        trial = [c for c in cur if x not in c]
        trial = [[l for l in c if l != -x] for c in trial]
        calls += 1
        if all(trial) and decide(trial):
            a[x], cur = True, trial
        else:
            a[x] = False
            cur = [[l for l in c if l != x] for c in cur if -x not in c]
    return a, calls
