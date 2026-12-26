"""Finite automata: DFAs and NFAs (with epsilon moves), the subset construction, products, complement,
minimisation by partition refinement, the table-filling algorithm, equivalence and decision properties.

A DFA's transition function is a dict {(state, symbol): state}; an NFA's is a dict {(state, symbol): set of states},
where the symbol "" (printed as the Greek epsilon) is an epsilon move. States may be any hashable values; the
constructions name new states with short strings so that tables print clearly.
"""
from collections import deque

EPS = ""


def _name(s):
    """A printable name for a state: a frozenset prints as {0,1,2}, sorted."""
    if isinstance(s, frozenset):
        if not s:
            return "{}"
        return "{" + ",".join(str(x) for x in sorted(s, key=_key)) + "}"
    return str(s)


def _key(x):
    return (0, x, "") if isinstance(x, int) else (1, 0, str(x))


class DFA:
    def __init__(self, states, alphabet, delta, start, accept):
        self.states = list(states)
        self.alphabet = list(alphabet)
        self.delta = dict(delta)
        self.start = start
        self.accept = set(accept)

    # ------------------------------------------------------------------ running
    def step(self, q, a):
        return self.delta.get((q, a))          # None: no move (the dead state of a partial DFA)

    def run(self, w):
        """The states visited on w, from the start state; stops early at a missing move (then ends with None)."""
        path, q = [self.start], self.start
        for a in w:
            q = self.step(q, a)
            path.append(q)
            if q is None:
                break
        return path

    def accepts(self, w):
        q = self.run(w)[-1]
        return q is not None and q in self.accept

    def language(self, max_len):
        """Every accepted string of length at most max_len, shortest first, then in alphabet order."""
        out, frontier = [], [("", self.start)]
        for n in range(max_len + 1):
            nxt = []
            for w, q in frontier:
                if q in self.accept:
                    out.append(w)
                for a in self.alphabet:
                    p = self.step(q, a)
                    if p is not None:
                        nxt.append((w + a, p))
            frontier = nxt
        return out

    # ------------------------------------------------------------------ shape
    def reachable(self):
        seen, todo = {self.start}, [self.start]
        while todo:
            q = todo.pop()
            for a in self.alphabet:
                p = self.step(q, a)
                if p is not None and p not in seen:
                    seen.add(p)
                    todo.append(p)
        return [q for q in self.states if q in seen]

    def complete(self, dead="dead"):
        """The same language with a total transition function: missing moves go to a new dead state."""
        if all((q, a) in self.delta for q in self.states for a in self.alphabet):
            return self
        d = dict(self.delta)
        for q in self.states + [dead]:
            for a in self.alphabet:
                d.setdefault((q, a), dead)
        return DFA(self.states + [dead], self.alphabet, d, self.start, self.accept)

    def complement(self):
        c = self.complete()
        return DFA(c.states, c.alphabet, c.delta, c.start, set(c.states) - c.accept)

    def table(self, marks=True):
        """The transition table as text: -> marks the start state, * the accepting states."""
        rows = []
        w = max(len(_name(q)) for q in self.states) + 3
        cw = max([len(_name(self.step(q, a))) if self.step(q, a) is not None else 1
                  for q in self.states for a in self.alphabet] + [2])
        head = " " * w + "".join(f"{(a if a else 'ε'):>{cw + 2}}" for a in self.alphabet)
        rows.append(head.rstrip())
        for q in self.states:
            tag = ("->" if q == self.start else "  ") + ("*" if q in self.accept else " ")
            if not marks:
                tag = "   "
            cells = "".join(f"{(_name(self.step(q, a)) if self.step(q, a) is not None else '-'):>{cw + 2}}"
                            for a in self.alphabet)
            rows.append(f"{tag}{_name(q):<{w - 3}}{cells}")
        return "\n".join(rows)

    def renamed(self, names=None):
        """A copy with states renamed 0, 1, 2, ... in breadth-first order from the start (or by a given dict)."""
        if names is None:
            names, order, todo = {}, [], deque([self.start])
            names[self.start] = 0
            while todo:
                q = todo.popleft()
                order.append(q)
                for a in self.alphabet:
                    p = self.step(q, a)
                    if p is not None and p not in names:
                        names[p] = len(names)
                        todo.append(p)
            for q in self.states:
                if q not in names:
                    names[q] = len(names)
        d = {(names[q], a): names[p] for (q, a), p in self.delta.items()}
        return DFA(sorted(set(names.values()), key=_key), self.alphabet, d, names[self.start],
                   {names[q] for q in self.accept})

    # ------------------------------------------------------------------ minimisation
    def minimize(self, labels=None, trace=None):
        """The minimal DFA by partition refinement (Moore's algorithm), after dropping unreachable states.

        labels: optional {state: label} for automata whose accepting states carry different labels (the tokens of
        a lexer): states with different labels are never merged. trace: a list that receives the partition after
        each round, as lists of state names. Returns (dfa, block_of) where block_of maps each old reachable state to
        the name of its block in the new DFA."""
        d = self.complete("dead")
        reach = d.reachable()
        lab = (lambda q: labels.get(q)) if labels else (lambda q: q in d.accept)
        blocks = {}
        for q in reach:
            blocks.setdefault(("acc" if q in d.accept else "rej", lab(q)), []).append(q)
        part = list(blocks.values())
        while True:
            if trace is not None:
                trace.append([[_name(q) for q in b] for b in part])
            index = {q: i for i, b in enumerate(part) for q in b}
            new = []
            for b in part:
                groups = {}
                for q in b:
                    sig = tuple(index[d.step(q, a)] for a in d.alphabet)
                    groups.setdefault(sig, []).append(q)
                new.extend(groups.values())
            if len(new) == len(part):
                break
            part = new
        index = {q: i for i, b in enumerate(part) for q in b}
        # name the blocks 0, 1, ... in breadth-first order from the start block
        order, seen, todo = [], {index[d.start]}, deque([index[d.start]])
        while todo:
            i = todo.popleft()
            order.append(i)
            rep = part[i][0]
            for a in d.alphabet:
                j = index[d.step(rep, a)]
                if j not in seen:
                    seen.add(j)
                    todo.append(j)
        name = {i: k for k, i in enumerate(order)}
        delta = {(name[index[q]], a): name[index[d.step(q, a)]] for q in [b[0] for b in part] for a in d.alphabet}
        accept = {name[index[q]] for q in reach if q in d.accept}
        m = DFA(sorted(name.values()), d.alphabet, delta, name[index[d.start]], accept)
        return m, {q: name[index[q]] for q in reach}

    def distinguishable_pairs(self):
        """The table-filling algorithm: {(p, q): round in which the pair was marked} for distinguishable pairs
        (round 0: one accepting, one not). Pairs never marked are equivalent."""
        d = self.complete("dead")
        qs = d.reachable()
        pairs = [(p, q) for i, p in enumerate(qs) for q in qs[i + 1:]]
        marked = {}
        for p, q in pairs:
            if (p in d.accept) != (q in d.accept):
                marked[(p, q)] = 0
        r = 0
        while True:
            r += 1
            new = {}
            for p, q in pairs:
                if (p, q) in marked:
                    continue
                for a in d.alphabet:
                    x, y = d.step(p, a), d.step(q, a)
                    if x != y and ((x, y) in marked or (y, x) in marked):
                        new[(p, q)] = r
                        break
            if not new:
                return marked
            marked.update(new)

    # ------------------------------------------------------------------ decision properties
    def is_empty(self):
        return not any(q in self.accept for q in self.reachable())

    def shortest_accepted(self):
        """A shortest accepted string, or None if the language is empty (breadth-first search)."""
        prev, todo = {self.start: None}, deque([self.start])
        while todo:
            q = todo.popleft()
            if q in self.accept:
                w = []
                while prev[q] is not None:
                    q0, a = prev[q]
                    w.append(a)
                    q = q0
                return "".join(reversed(w))
            for a in self.alphabet:
                p = self.step(q, a)
                if p is not None and p not in prev:
                    prev[p] = (q, a)
                    todo.append(p)
        return None

    def is_finite(self):
        """True if the language is finite: no cycle among states that are reachable and can reach acceptance."""
        reach = set(self.reachable())
        rev = {}
        for (q, a), p in self.delta.items():
            rev.setdefault(p, set()).add(q)
        live, todo = set(q for q in reach if q in self.accept), [q for q in reach if q in self.accept]
        while todo:
            q = todo.pop()
            for r in rev.get(q, ()):
                if r in reach and r not in live:
                    live.add(r)
                    todo.append(r)
        colour = {}

        def cyc(q):
            colour[q] = 1
            for a in self.alphabet:
                p = self.step(q, a)
                if p in live:
                    if colour.get(p) == 1 or (p not in colour and cyc(p)):
                        return True
            colour[q] = 2
            return False
        return not any(q not in colour and cyc(q) for q in live)

    def equivalent(self, other):
        """(True, None) if both accept the same language, else (False, w) with a shortest string w accepted by
        exactly one of them (breadth-first search over the product)."""
        a, b = self.complete("dead1"), other.complete("dead2")
        assert set(a.alphabet) == set(b.alphabet), "different alphabets"
        start = (a.start, b.start)
        prev, todo = {start: None}, deque([start])
        while todo:
            p, q = todo.popleft()
            if (p in a.accept) != (q in b.accept):
                w, s = [], (p, q)
                while prev[s] is not None:
                    s, c = prev[s]
                    w.append(c)
                return False, "".join(reversed(w))
            for c in a.alphabet:
                s = (a.step(p, c), b.step(q, c))
                if s not in prev:
                    prev[s] = ((p, q), c)
                    todo.append(s)
        return True, None

    def to_dot(self, name="dfa"):
        return _dot(self.states, [(q, a, p) for (q, a), p in self.delta.items()], self.start, self.accept, name)


def product(d1, d2, mode="and"):
    """The product automaton of two DFAs over the same alphabet: mode 'and' (intersection), 'or' (union),
    'diff' (d1 minus d2) or 'xor' (symmetric difference). States are pairs, named 'p,q'."""
    a, b = d1.complete("x"), d2.complete("y")
    ok = {"and": lambda x, y: x and y, "or": lambda x, y: x or y, "diff": lambda x, y: x and not y,
          "xor": lambda x, y: x != y}[mode]
    start = (a.start, b.start)
    states, delta, todo = [start], {}, deque([start])
    while todo:
        p, q = s = todo.popleft()
        for c in a.alphabet:
            t = (a.step(p, c), b.step(q, c))
            delta[(s, c)] = t
            if t not in states:
                states.append(t)
                todo.append(t)
    name = {s: f"{s[0]},{s[1]}" for s in states}
    acc = {name[s] for s in states if ok(s[0] in a.accept, s[1] in b.accept)}
    return DFA([name[s] for s in states], a.alphabet, {(name[s], c): name[t] for (s, c), t in delta.items()},
               name[start], acc)


class NFA:
    def __init__(self, states, alphabet, delta, start, accept):
        self.states = list(states)
        self.alphabet = [a for a in alphabet if a != EPS]
        self.delta = {k: set(v) for k, v in delta.items()}
        self.start = start
        self.accept = set(accept)

    def moves(self, q, a):
        return self.delta.get((q, a), set())

    def eclose(self, S):
        """The epsilon closure of a set of states."""
        out, todo = set(S), list(S)
        while todo:
            q = todo.pop()
            for p in self.moves(q, EPS):
                if p not in out:
                    out.add(p)
                    todo.append(p)
        return frozenset(out)

    def move(self, S, a):
        return frozenset(p for q in S for p in self.moves(q, a))

    def run(self, w):
        """The sets of states the NFA can be in after each prefix of w (the simulation of Lecture 3)."""
        S = self.eclose({self.start})
        out = [S]
        for a in w:
            S = self.eclose(self.move(S, a))
            out.append(S)
        return out

    def accepts(self, w):
        return bool(self.run(w)[-1] & self.accept)

    def to_dfa(self, trace=None, keep_empty=False):
        """The subset construction: a DFA whose states are frozensets of NFA states (only the reachable ones).
        The empty set (the dead state) is left out unless keep_empty. trace receives (S, a, T) for every move."""
        start = self.eclose({self.start})
        states, delta, todo = [start], {}, deque([start])
        while todo:
            S = todo.popleft()
            for a in self.alphabet:
                T = self.eclose(self.move(S, a))
                if not T and not keep_empty:
                    continue
                if trace is not None:
                    trace.append((S, a, T))
                delta[(S, a)] = T
                if T not in states:
                    states.append(T)
                    todo.append(T)
        return DFA(states, self.alphabet, delta, start, {S for S in states if S & self.accept})

    def table(self):
        alph = self.alphabet + ([EPS] if any(a == EPS for (_, a) in self.delta) else [])
        cells = {(q, a): ("{" + ",".join(str(p) for p in sorted(self.moves(q, a), key=_key)) + "}"
                          if self.moves(q, a) else "-") for q in self.states for a in alph}
        cw = max(len(c) for c in cells.values()) + 2
        w = max(len(str(q)) for q in self.states) + 3
        rows = [(" " * w + "".join(f"{(a if a else 'ε'):>{cw}}" for a in alph)).rstrip()]
        for q in self.states:
            tag = ("->" if q == self.start else "  ") + ("*" if q in self.accept else " ")
            rows.append(f"{tag}{str(q):<{w - 3}}" + "".join(f"{cells[(q, a)]:>{cw}}" for a in alph))
        return "\n".join(rows)

    def to_dot(self, name="nfa"):
        edges = [(q, a, p) for (q, a), ps in self.delta.items() for p in ps]
        return _dot(self.states, edges, self.start, self.accept, name)


def _dot(states, edges, start, accept, name):
    """Graphviz text of an automaton; edges with the same ends are merged into one labelled edge."""
    lab = {}
    for q, a, p in edges:
        lab.setdefault((q, p), []).append(a if a != EPS else "ε")
    out = [f"digraph {name} {{", "  rankdir=LR;", '  node [shape=circle, fontname="Helvetica"];',
           '  edge [fontname="Helvetica"];', '  __start [shape=point, width=0.08];']
    for q in states:
        shape = "doublecircle" if q in accept else "circle"
        out.append(f'  "{_name(q)}" [shape={shape}];')
    out.append(f'  __start -> "{_name(start)}";')
    for (q, p), syms in lab.items():
        out.append(f'  "{_name(q)}" -> "{_name(p)}" [label="{",".join(sorted(syms))}"];')
    out.append("}")
    return "\n".join(out)


def nth_from_end_nfa(n, alphabet="ab", symbol="a"):
    """The NFA with n + 1 states for 'the n-th symbol from the end is symbol' (the worst case of Lecture 3)."""
    delta = {(0, a): {0} for a in alphabet}
    delta[(0, symbol)] = {0, 1}
    for i in range(1, n):
        for a in alphabet:
            delta[(i, a)] = {i + 1}
    return NFA(range(n + 1), alphabet, delta, 0, {n})
