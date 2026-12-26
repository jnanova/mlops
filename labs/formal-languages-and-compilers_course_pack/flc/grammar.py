"""Context-free grammars and parsers (Unit 2): FIRST and FOLLOW, simplification and Chomsky normal form, the CYK
algorithm, counting parse trees, removal of left recursion, LL(1) tables and parsing, LR(0) automata, and SLR(1),
canonical LR(1) and LALR(1) tables with an LR parser.

A grammar is written one nonterminal a line, alternatives separated by |, symbols separated by spaces:

    E -> E + T | T
    T -> T * F | F
    F -> ( E ) | id

The first left-hand side is the start symbol; every symbol that is not on a left-hand side is a terminal; ε is the
empty string. A parse tree is a pair (symbol, children) for a nonterminal and the terminal itself for a leaf.
"""
from collections import deque

EPS = "ε"
END = "$"


class Grammar:
    def __init__(self, text=None, prods=None, start=None):
        self.prods = []                                  # list of (lhs, rhs tuple)
        if text is not None:
            for line in text.strip().splitlines():
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                lhs, rhs = line.split("->")
                for alt in rhs.split("|"):
                    syms = tuple(s for s in alt.split() if s != EPS)
                    self.prods.append((lhs.strip(), syms))
        if prods is not None:
            self.prods = [(a, tuple(r)) for a, r in prods]
        self.start = start or self.prods[0][0]
        self._index()

    def _index(self):
        self.nonterminals = []
        for a, _ in self.prods:
            if a not in self.nonterminals:
                self.nonterminals.append(a)
        if self.start not in self.nonterminals:
            self.nonterminals.insert(0, self.start)
        self.terminals = []
        for _, r in self.prods:
            for s in r:
                if s not in self.nonterminals and s not in self.terminals:
                    self.terminals.append(s)

    def alts(self, a):
        return [r for x, r in self.prods if x == a]

    def __str__(self):
        out = []
        for a in self.nonterminals:
            rs = [" ".join(r) if r else EPS for r in self.alts(a)]
            if rs:
                out.append(f"{a} -> " + " | ".join(rs))
        return "\n".join(out)

    def numbered(self):
        """The productions, one a line, numbered from 1 (the numbers used in LR tables)."""
        return "\n".join(f"({i}) {a} -> {' '.join(r) if r else EPS}" for i, (a, r) in enumerate(self.prods, 1))

    # ------------------------------------------------------------------ FIRST and FOLLOW
    def nullable(self):
        nul = set()
        changed = True
        while changed:
            changed = False
            for a, r in self.prods:
                if a not in nul and all(s in nul for s in r):
                    nul.add(a)
                    changed = True
        return nul

    def first(self, trace=None):
        """FIRST sets of the nonterminals, by iterating to a fixed point (EPS marks a nullable nonterminal).
        trace receives a copy of the sets after each round."""
        nul = self.nullable()
        F = {a: set() for a in self.nonterminals}
        changed = True
        while changed:
            changed = False
            for a, r in self.prods:
                new = self._first_seq(r, F, nul)
                if not new <= F[a]:
                    F[a] |= new
                    changed = True
            if trace is not None:
                trace.append({a: set(v) for a, v in F.items()})
        return F

    def _first_seq(self, seq, F, nul):
        out = set()
        for s in seq:
            if s in F:
                out |= F[s] - {EPS}
                if s not in nul:
                    return out
            else:
                out.add(s)
                return out
        out.add(EPS)
        return out

    def first_seq(self, seq):
        return self._first_seq(seq, self.first(), self.nullable())

    def follow(self, F=None):
        F = F or self.first()
        nul = self.nullable()
        FO = {a: set() for a in self.nonterminals}
        FO[self.start].add(END)
        changed = True
        while changed:
            changed = False
            for a, r in self.prods:
                for i, s in enumerate(r):
                    if s not in FO:
                        continue
                    rest = self._first_seq(r[i + 1:], F, nul)
                    new = (rest - {EPS}) | (FO[a] if EPS in rest else set())
                    if not new <= FO[s]:
                        FO[s] |= new
                        changed = True
        return FO

    # ------------------------------------------------------------------ transformations
    def remove_left_recursion(self):
        """The algorithm of Lecture 15 (nonterminals in their order; substitute, then remove immediate left
        recursion with a new nonterminal A'). Assumes no cycles A =>+ A and no epsilon productions on the cycle."""
        nts = list(self.nonterminals)
        P = {a: [list(r) for r in self.alts(a)] for a in nts}
        order = list(nts)
        for i, ai in enumerate(order):
            for aj in order[:i]:
                new = []
                for r in P[ai]:
                    if r and r[0] == aj:
                        new += [d + r[1:] for d in P[aj]]
                    else:
                        new.append(r)
                P[ai] = new
            rec = [r[1:] for r in P[ai] if r and r[0] == ai]
            if rec:
                other = [r for r in P[ai] if not (r and r[0] == ai)]
                a2 = ai + "'"
                P[ai] = [r + [a2] for r in other]
                P[a2] = [r + [a2] for r in rec] + [[]]
                nts.insert(nts.index(ai) + 1, a2)
        return Grammar(prods=[(a, r) for a in nts for r in P[a]], start=self.start)

    def left_factor(self):
        """Left factoring: alternatives with a common prefix get a new nonterminal for the rest."""
        P = {a: [tuple(r) for r in self.alts(a)] for a in self.nonterminals}
        nts = list(self.nonterminals)
        changed = True
        while changed:
            changed = False
            for a in list(nts):
                groups = {}
                for r in P[a]:
                    if r:
                        groups.setdefault(r[0], []).append(r)
                for head, rs in groups.items():
                    if len(rs) < 2:
                        continue
                    k = 1
                    while all(len(r) > k for r in rs) and len({r[k] for r in rs}) == 1:
                        k += 1
                    pre = rs[0][:k]
                    name = a + "'"
                    while name in P:
                        name += "'"
                    P[a] = [r for r in P[a] if r not in rs] + [pre + (name,)]
                    P[name] = [r[k:] for r in rs]
                    nts.insert(nts.index(a) + 1, name)
                    changed = True
                    break
                if changed:
                    break
        return Grammar(prods=[(a, r) for a in nts for r in P[a]], start=self.start)

    def remove_useless(self):
        gen = set()
        changed = True
        while changed:
            changed = False
            for a, r in self.prods:
                if a not in gen and all(s in gen or s not in self.nonterminals for s in r):
                    gen.add(a)
                    changed = True
        prods = [(a, r) for a, r in self.prods if a in gen and all(s in gen or s not in self.nonterminals for s in r)]
        reach, todo = {self.start}, [self.start]
        while todo:
            a = todo.pop()
            for x, r in prods:
                if x == a:
                    for s in r:
                        if s in self.nonterminals and s not in reach:
                            reach.add(s)
                            todo.append(s)
        return Grammar(prods=[(a, r) for a, r in prods if a in reach], start=self.start)

    def to_cnf(self):
        """Chomsky normal form by the steps of Lecture 12: a new start S0; remove epsilon productions; remove unit
        productions; remove useless symbols; replace terminals in long bodies (T_a -> a); split long bodies
        (A_1, A_2, ...). The new start keeps S0 -> ε if the language contains the empty string."""
        s0 = self.start + "0"
        P = [(s0, (self.start,))] + list(self.prods)
        nts = [s0] + list(self.nonterminals)
        # 1. epsilon productions
        nul = Grammar(prods=P, start=s0).nullable()
        new = set()
        for a, r in P:
            opts = [[]]
            for s in r:
                opts = [o + [s] for o in opts] + ([list(o) for o in opts] if s in nul else [])
            for o in opts:
                if o:
                    new.add((a, tuple(o)))
        if s0 in nul:
            new.add((s0, ()))
        P = sorted(new, key=lambda p: (nts.index(p[0]), p[1]))
        # 2. unit productions
        unit = {a: {a} for a in nts}
        changed = True
        while changed:
            changed = False
            for a, r in P:
                if len(r) == 1 and r[0] in nts:
                    for x in nts:
                        if a in unit[x] and r[0] not in unit[x]:
                            unit[x].add(r[0])
                            changed = True
        P2 = []
        for x in nts:
            for b in [b for b in nts if b in unit[x]]:
                for a, r in P:
                    if a == b and not (len(r) == 1 and r[0] in nts) and (x, r) not in P2:
                        P2.append((x, r))
        g = Grammar(prods=P2, start=s0).remove_useless()
        # 3. terminals in long bodies, then long bodies
        out, tname, k, tails = [], {}, 0, {}
        for a, r in g.prods:
            if len(r) >= 2:
                r2 = []
                for s in r:
                    if s in g.terminals:
                        if s not in tname:
                            tname[s] = "T_" + s
                        r2.append(tname[s])
                    else:
                        r2.append(s)
                r = tuple(r2)
            while len(r) > 2:
                tail = r[1:]
                if tail in tails:                       # the same tail gets the same new nonterminal
                    out.append((a, (r[0], tails[tail])))
                    break
                k += 1
                nn = f"A{k}"
                tails[tail] = nn
                out.append((a, (r[0], nn)))
                a, r = nn, tail
            else:
                out.append((a, r))
        out += [(n, (t,)) for t, n in tname.items()]
        return Grammar(prods=out, start=s0)

    # ------------------------------------------------------------------ CYK and counting trees
    def cyk(self, w):
        """The CYK table of a grammar in Chomsky normal form for the list of terminals w:
        table[(i, l)] = the nonterminals that derive w[i:i+l]. Returns (accepted, table)."""
        n = len(w)
        if n == 0:
            return (self.start, ()) in self.prods, {}
        T = {}
        for i, a in enumerate(w):
            T[(i, 1)] = {x for x, r in self.prods if r == (a,)}
        for l in range(2, n + 1):
            for i in range(n - l + 1):
                S = set()
                for k in range(1, l):
                    for x, r in self.prods:
                        if len(r) == 2 and r[0] in T[(i, k)] and r[1] in T[(i + k, l - k)]:
                            S.add(x)
                T[(i, l)] = S
        return self.start in T[(0, n)], T

    def cyk_table(self, w, T=None):
        """The CYK table as text, in the usual triangle: row l holds the spans of length l."""
        if T is None:
            T = self.cyk(w)[1]
        n = len(w)
        cell = {k: ("{" + ",".join(sorted(v, key=lambda s: self.nonterminals.index(s)
                                           if s in self.nonterminals else 99)) + "}" if v else "∅")
                for k, v in T.items()}
        cw = max([len(c) for c in cell.values()] + [len(a) for a in w]) + 2
        rows = []
        for l in range(n, 0, -1):
            rows.append(f"l={l:<2}" + "".join(f"{cell[(i, l)]:^{cw}}" for i in range(n - l + 1)).rstrip())
        rows.append("    " + "".join(f"{a:^{cw}}" for a in w).rstrip())
        return "\n".join(rows)

    def count_trees(self, w):
        """The number of parse trees of the list of terminals w (grammars without epsilon productions)."""
        memo, active = {}, set()
        n = len(w)

        def c(sym, i, j):
            if sym not in self.nonterminals:
                return 1 if j - i == 1 and w[i] == sym else 0
            key = (sym, i, j)
            if key in memo:
                return memo[key]
            if key in active:
                return 0                              # a cycle of unit productions adds no new tree
            active.add(key)
            total = 0
            for a, r in self.prods:
                if a == sym and r:
                    total += splits(r, i, j)
            active.discard(key)
            memo[key] = total
            return total

        def splits(r, i, j):
            if len(r) == 1:
                return c(r[0], i, j)
            total = 0
            for k in range(i + 1, j - len(r) + 2):
                left = c(r[0], i, k)
                if left:
                    total += left * splits(r[1:], k, j)
            return total
        return c(self.start, 0, n)

    def trees(self, w, limit=10):
        """Up to limit parse trees of w (grammars without epsilon productions), for the ambiguity demonstrations."""
        n = len(w)

        def t(sym, i, j, depth=0):
            if depth > 3 * n + 5:
                return []
            if sym not in self.nonterminals:
                return [sym] if j - i == 1 and w[i] == sym else []
            out = []
            for a, r in self.prods:
                if a == sym and r:
                    for kids in seqs(r, i, j, depth):
                        out.append((sym, kids))
                        if len(out) >= limit:
                            return out
            return out

        def seqs(r, i, j, depth):
            if len(r) == 1:
                return [[x] for x in t(r[0], i, j, depth + 1)]
            out = []
            for k in range(i + 1, j - len(r) + 2):
                for x in t(r[0], i, k, depth + 1):
                    for rest in seqs(r[1:], k, j, depth):
                        out.append([x] + rest)
            return out
        return t(self.start, 0, n)[:limit]

    # ------------------------------------------------------------------ LL(1)
    def ll1_table(self):
        """The predictive parsing table {(A, a): [production numbers]} (numbers from 1) and its conflicts."""
        F, FO = self.first(), self.follow()
        nul = self.nullable()
        M = {}
        for k, (a, r) in enumerate(self.prods, 1):
            fs = self._first_seq(r, F, nul)
            for t in fs - {EPS}:
                M.setdefault((a, t), []).append(k)
            if EPS in fs:
                for t in FO[a]:
                    M.setdefault((a, t), []).append(k)
        conflicts = {key: v for key, v in M.items() if len(v) > 1}
        return M, conflicts

    def ll1_table_text(self, M=None):
        M = M or self.ll1_table()[0]
        cols = self.terminals + [END]
        cw = max([len(c) for c in cols] + [len(",".join(map(str, v))) for v in M.values()]) + 2
        w = max(len(a) for a in self.nonterminals) + 2
        rows = [" " * w + "".join(f"{c:>{cw}}" for c in cols)]
        for a in self.nonterminals:
            rows.append(f"{a:<{w}}" + "".join(f"{','.join(map(str, M.get((a, c), []))) or '.':>{cw}}"
                                             for c in cols))
        return "\n".join(rows)

    def ll1_parse(self, tokens, trace=None):
        """Table-driven LL(1) parsing of a list of terminals. Returns the parse tree, or raises SyntaxError.
        trace receives (stack, rest of input, action) for every step."""
        M, conf = self.ll1_table()
        if conf:
            raise ValueError("not LL(1): conflicts at " + ", ".join(f"{a},{t}" for a, t in conf))
        inp = list(tokens) + [END]
        root = [self.start, []]
        stack = [(END, None), (self.start, root)]
        i = 0
        while True:
            top, node = stack[-1]
            a = inp[i]
            show = lambda: (" ".join(s for s, _ in reversed(stack)), " ".join(inp[i:]))
            if top == END and a == END:
                if trace is not None:
                    trace.append(show() + ("accept",))
                break
            if top not in self.nonterminals:
                if top != a:
                    raise SyntaxError(f"expected {top}, found {a}")
                if trace is not None:
                    trace.append(show() + (f"match {a}",))
                stack.pop()
                i += 1
                continue
            ks = M.get((top, a))
            if not ks:
                raise SyntaxError(f"no rule for {top} on {a}")
            k = ks[0]
            lhs, r = self.prods[k - 1]
            if trace is not None:
                trace.append(show() + (f"{lhs} -> {' '.join(r) if r else EPS}",))
            stack.pop()
            kids = [[s, []] if s in self.nonterminals else s for s in r]
            node[1].extend(kids if r else [EPS])
            for s, kid in reversed(list(zip(r, kids))):
                stack.append((s, kid if s in self.nonterminals else None))
        return _freeze(root)

    # ------------------------------------------------------------------ LR
    def augmented(self):
        g = Grammar(prods=[(self.start + "'", (self.start,))] + self.prods, start=self.start + "'")
        return g

    def lr0_items(self):
        """The LR(0) automaton of the augmented grammar: (states, goto). A state is a frozenset of items (p, dot),
        p indexing the augmented grammar's productions (0 is S' -> S)."""
        G = self.augmented()

        def closure(I):
            I, todo = set(I), list(I)
            while todo:
                p, d = todo.pop()
                r = G.prods[p][1]
                if d < len(r) and r[d] in G.nonterminals:
                    for q, (a, _) in enumerate(G.prods):
                        if a == r[d] and (q, 0) not in I:
                            I.add((q, 0))
                            todo.append((q, 0))
            return frozenset(I)
        states = [closure({(0, 0)})]
        goto, todo = {}, deque([0])
        while todo:
            i = todo.popleft()
            syms = []
            for p, d in sorted(states[i]):
                r = G.prods[p][1]
                if d < len(r) and r[d] not in syms:
                    syms.append(r[d])
            for x in syms:
                J = closure({(p, d + 1) for p, d in states[i] if d < len(G.prods[p][1]) and G.prods[p][1][d] == x})
                if J not in states:
                    states.append(J)
                    todo.append(len(states) - 1)
                goto[(i, x)] = states.index(J)
        return G, states, goto

    def item_text(self, G, item, la=None):
        p, d = item
        a, r = G.prods[p]
        body = list(r[:d]) + ["·"] + list(r[d:])
        s = f"{a} -> {' '.join(body)}"
        return s + (f", {la}" if la else "")

    def lr1_items(self):
        """The canonical LR(1) automaton: states are frozensets of (p, dot, lookahead)."""
        G = self.augmented()
        F, nul = G.first(), G.nullable()

        def closure(I):
            I, todo = set(I), list(I)
            while todo:
                p, d, la = todo.pop()
                r = G.prods[p][1]
                if d < len(r) and r[d] in G.nonterminals:
                    look = G._first_seq(r[d + 1:] + (la,), F, nul) - {EPS}
                    for q, (a, _) in enumerate(G.prods):
                        if a == r[d]:
                            for b in look:
                                if (q, 0, b) not in I:
                                    I.add((q, 0, b))
                                    todo.append((q, 0, b))
            return frozenset(I)
        states = [closure({(0, 0, END)})]
        goto, todo = {}, deque([0])
        while todo:
            i = todo.popleft()
            syms = []
            for p, d, la in sorted(states[i]):
                r = G.prods[p][1]
                if d < len(r) and r[d] not in syms:
                    syms.append(r[d])
            for x in syms:
                J = closure({(p, d + 1, la) for p, d, la in states[i]
                             if d < len(G.prods[p][1]) and G.prods[p][1][d] == x})
                if J not in states:
                    states.append(J)
                    todo.append(len(states) - 1)
                goto[(i, x)] = states.index(J)
        return G, states, goto

    def lr_table(self, kind="slr", prec=None):
        """ACTION and GOTO tables: kind 'lr0', 'slr', 'lr1' or 'lalr'. Actions: ('s', j), ('r', k) with k the
        production number of the original grammar (from 1), ('acc',). prec: optional {terminal: (level, assoc)}
        that resolves shift-reduce conflicts as parser generators do (the production takes the level of its last
        terminal). Returns (action, goto, conflicts, nstates); action[(i, a)] is a list when it holds a conflict."""
        if kind in ("lr0", "slr"):
            G, states, gt = self.lr0_items()
            items = [{(p, d, None) for p, d in I} for I in states]
        else:
            G, states, gt = self.lr1_items()
            items = [set(I) for I in states]
            if kind == "lalr":
                core = lambda I: frozenset((p, d) for p, d, _ in I)
                groups = []
                for i, I in enumerate(states):
                    c = core(I)
                    for g in groups:
                        if core(states[g[0]]) == c:
                            g.append(i)
                            break
                    else:
                        groups.append([i])
                new_of = {i: k for k, g in enumerate(groups) for i in g}
                items = [set().union(*[states[i] for i in g]) for g in groups]
                gt = {(new_of[i], x): new_of[j] for (i, x), j in gt.items()}
        FO = G.follow() if kind == "slr" else None
        terms = G.terminals + [END]
        action, conflicts = {}, {}

        def put(i, a, act):
            cur = action.get((i, a))
            if cur is None:
                action[(i, a)] = act
            elif cur != act:
                lst = cur if isinstance(cur, list) else [cur]
                if act not in lst:
                    lst.append(act)
                action[(i, a)] = lst
        for i, I in enumerate(items):
            for p, d, la in I:
                a, r = G.prods[p]
                if d < len(r):
                    x = r[d]
                    if x in G.terminals:
                        put(i, x, ("s", gt[(i, x)]))
                elif p == 0:
                    put(i, END, ("acc",))
                else:
                    look = terms if kind == "lr0" else (FO[a] if kind == "slr" else {la})
                    for t in look:
                        put(i, t, ("r", p))
        if prec:
            for key, v in list(action.items()):
                if isinstance(v, list) and len(v) == 2 and {x[0] for x in v} == {"s", "r"}:
                    sh = next(x for x in v if x[0] == "s")
                    rd = next(x for x in v if x[0] == "r")
                    term = key[1]
                    lastt = [s for s in G.prods[rd[1]][1] if s in G.terminals]
                    if term in prec and lastt and lastt[-1] in prec:
                        lt, la_ = prec[term]
                        lp, _ = prec[lastt[-1]]
                        if lp > lt or (lp == lt and la_ == "left"):
                            action[key] = rd
                        elif lt > lp or (lp == lt and la_ == "right"):
                            action[key] = sh
        for key, v in action.items():
            if isinstance(v, list):
                conflicts[key] = v
        goto = {(i, x): j for (i, x), j in gt.items() if x in G.nonterminals}
        return action, goto, conflicts, len(items)

    def lr_table_text(self, action, goto, n):
        terms = self.terminals + [END]
        nts = self.nonterminals

        def show(v):
            if v is None:
                return "."
            vs = v if isinstance(v, list) else [v]
            return "/".join("acc" if x[0] == "acc" else f"{x[0]}{x[1]}" for x in vs)
        cols = terms + nts
        cw = max([len(c) for c in cols] + [len(show(v)) for v in action.values()] + [3]) + 1
        rows = ["st " + "".join(f"{c:>{cw}}" for c in cols)]
        for i in range(n):
            cells = [show(action.get((i, t))) for t in terms] + [str(goto[(i, x)]) if (i, x) in goto else "."
                                                                  for x in nts]
            rows.append(f"{i:<3}" + "".join(f"{c:>{cw}}" for c in cells))
        return "\n".join(rows)

    def lr_parse(self, tokens, action, goto, trace=None):
        """The LR parsing algorithm with the tables of lr_table. Returns the parse tree; raises SyntaxError.
        trace receives (stack of states, rest of input, action) at each step."""
        inp = list(tokens) + [END]
        states, nodes, i = [0], [], 0
        while True:
            a = inp[i]
            act = action.get((states[-1], a))
            if isinstance(act, list):
                act = act[0]
            if trace is not None:
                what = ("accept" if act and act[0] == "acc" else
                        f"shift {act[1]}" if act and act[0] == "s" else
                        f"reduce by ({act[1]}) {self.prods[act[1] - 1][0]} -> "
                        f"{' '.join(self.prods[act[1] - 1][1]) or EPS}" if act else "error")
                trace.append((" ".join(map(str, states)), " ".join(inp[i:]), what))
            if act is None:
                raise SyntaxError(f"unexpected {a} in state {states[-1]}")
            if act[0] == "acc":
                return _freeze(nodes[-1])
            if act[0] == "s":
                states.append(act[1])
                nodes.append(a)
                i += 1
            else:
                lhs, r = self.prods[act[1] - 1]
                kids = nodes[len(nodes) - len(r):] if r else [EPS]
                if r:
                    del nodes[len(nodes) - len(r):]
                    del states[len(states) - len(r):]
                nodes.append([lhs, kids])
                states.append(goto[(states[-1], lhs)])


# ---------------------------------------------------------------------- trees
def _freeze(t):
    if isinstance(t, list):
        return (t[0], [_freeze(k) for k in t[1]])
    return t


def tree_text(t, indent=""):
    """A parse tree as indented text, one symbol a line."""
    if isinstance(t, tuple):
        out = [indent + t[0]]
        for k in t[1]:
            out.append(tree_text(k, indent + "  "))
        return "\n".join(out)
    return indent + t


def bracketed(t):
    """A parse tree in one line: [E [E [T [F id]]] + [T [F id]]]."""
    if isinstance(t, tuple):
        return "[" + t[0] + " " + " ".join(bracketed(k) for k in t[1]) + "]"
    return t


def yield_of(t):
    if isinstance(t, tuple):
        return [x for k in t[1] for x in yield_of(k)]
    return [] if t == EPS else [t]


def leftmost_derivation(t):
    """The sentential forms of the leftmost derivation that a parse tree describes."""
    forms = [[t]]
    while True:
        cur = forms[-1]
        k = next((i for i, x in enumerate(cur) if isinstance(x, tuple)), None)
        if k is None:
            break
        kids = [x for x in cur[k][1] if x != EPS]
        forms.append(cur[:k] + kids + cur[k + 1:])
    return [" ".join(x[0] if isinstance(x, tuple) else x for x in f) or EPS for f in forms]
