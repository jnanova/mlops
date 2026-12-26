"""Data-flow analysis on the flow graph of a function (Lecture 42): an iterative solver for any framework, and
three analyses: reaching definitions (forward, union), live variables (backward, union) and available expressions
(forward, intersection).

Each analysis returns (IN, OUT, rounds): dicts from block names to frozensets, and the number of passes over the
blocks until nothing changed (the last pass changes nothing).
"""
from .ir import BINOPS


def solve(bs, direction, meet, gen, kill, top, entry_value=frozenset(), trace=None):
    """The iterative algorithm. direction 'forward' or 'backward'; meet 'union' or 'intersection'; gen and kill
    are dicts of sets per block; top is the starting value of every block (the empty set for union, the universe
    for intersection); entry_value is the value at the entry (forward) or exit (backward)."""
    names = [b.name for b in bs]
    by = {b.name: b for b in bs}
    IN = {n: frozenset(top) for n in names}
    OUT = {n: frozenset(top) for n in names}
    order = names if direction == "forward" else list(reversed(names))
    rounds = 0
    while True:
        rounds += 1
        changed = False
        for n in order:
            b = by[n]
            if direction == "forward":
                preds = [p.name for p in b.pred]
                if b is bs[0]:
                    inv = frozenset(entry_value) if not preds else _meet([OUT[p] for p in preds] + [entry_value], meet)
                else:
                    inv = _meet([OUT[p] for p in preds], meet) if preds else frozenset(top if meet == "intersection" else ())
                outv = frozenset(gen[n] | (inv - kill[n]))
                if inv != IN[n] or outv != OUT[n]:
                    changed = True
                IN[n], OUT[n] = inv, outv
            else:
                succs = [s.name for s in b.succ]
                outv = _meet([IN[s] for s in succs], meet) if succs else frozenset(entry_value)
                inv = frozenset(gen[n] | (outv - kill[n]))
                if inv != IN[n] or outv != OUT[n]:
                    changed = True
                IN[n], OUT[n] = inv, outv
        if trace is not None:
            trace.append(({n: set(IN[n]) for n in names}, {n: set(OUT[n]) for n in names}))
        if not changed:
            return IN, OUT, rounds


def _meet(vals, meet):
    vals = list(vals)
    if not vals:
        return frozenset()
    r = set(vals[0])
    for v in vals[1:]:
        r = r | set(v) if meet == "union" else r & set(v)
    return frozenset(r)


# ---------------------------------------------------------------------- live variables
def liveness(bs, trace=None):
    """Live variables: use[B] = names read before any write in B; def[B] = names written in B."""
    gen, kill = {}, {}
    for b in bs:
        use, d = set(), set()
        for i in b.code:
            use |= {x for x in i.uses() if x not in d}
            d |= set(i.defs())
        gen[b.name], kill[b.name] = use, d
    return solve(bs, "backward", "union", gen, kill, frozenset(), trace=trace)


def live_after(b, live_out):
    """The live set after each instruction of block b, from its live-out set (walking backwards)."""
    live, out = set(live_out), []
    for i in reversed(b.code):
        out.append(set(live))
        live -= set(i.defs())
        live |= set(i.uses())
    return list(reversed(out))


# ---------------------------------------------------------------------- reaching definitions
def definitions(bs):
    """Number the definitions d1, d2, ... in order: {name: (block, instruction, variable)}."""
    out = {}
    for b in bs:
        for i in b.code:
            for v in i.defs():
                out[f"d{len(out) + 1}"] = (b.name, i, v)
    return out


def reaching(bs, trace=None):
    defs = definitions(bs)
    of_var = {}
    for d, (_, _, v) in defs.items():
        of_var.setdefault(v, set()).add(d)
    gen, kill = {}, {}
    for b in bs:
        g, k = {}, set()
        for d, (bn, i, v) in defs.items():
            if bn == b.name:
                g[v] = d                              # the last definition of v in the block reaches the end
                k |= of_var[v]
        gen[b.name] = set(g.values())
        kill[b.name] = k - set(g.values())
    IN, OUT, r = solve(bs, "forward", "union", gen, kill, frozenset(), trace=trace)
    return IN, OUT, r, defs


# ---------------------------------------------------------------------- available expressions
def expressions(bs):
    ex = []
    for b in bs:
        for i in b.code:
            if i.op in BINOPS:
                e = (i.op, i.a, i.b)
                if e not in ex:
                    ex.append(e)
    return ex


def available(bs, trace=None):
    allx = expressions(bs)
    gen, kill = {}, {}
    for b in bs:
        g, k = set(), set()
        for i in b.code:
            if i.op in BINOPS:
                g.add((i.op, i.a, i.b))
            for v in i.defs():
                dead = {e for e in allx if v in (e[1], e[2])}
                g -= dead
                k |= dead
        gen[b.name], kill[b.name] = g, k - g
    return solve(bs, "forward", "intersection", gen, kill, frozenset(allx), entry_value=frozenset(), trace=trace)


def expr_text(e):
    return f"{e[1]} {e[0]} {e[2]}"


def sets_text(IN, OUT, fmt=lambda x: str(x), names=None):
    rows = []
    for n in names or IN:
        f = lambda s: "{" + ", ".join(sorted(fmt(x) for x in s)) + "}"
        rows.append(f"{n}: IN = {f(IN[n])}  OUT = {f(OUT[n])}")
    return "\n".join(rows)
