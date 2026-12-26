"""Pushdown automata (Lecture 13): nondeterministic PDAs simulated by breadth-first search over instantaneous
descriptions, and the construction of a PDA from a context-free grammar.

Transitions: {(state, input symbol or "", top of stack): set of (new state, string pushed)}. The string pushed
replaces the top symbol; its first character becomes the new top ("" pops). Stack symbols are single characters,
except that construction from a grammar uses the grammar's symbols as a tuple stack (see from_grammar).
"""
from collections import deque


class PDA:
    def __init__(self, states, delta, start, start_stack, accept=(), by="final"):
        # the moves of each key keep the order in which they are given (no set: a set of strings is iterated in an
        # order that changes from one run of Python to the next, and so would the search and its count of IDs)
        self.states, self.delta = list(states), {k: list(dict.fromkeys(v)) for k, v in delta.items()}
        self.start, self.z0, self.accept, self.by = start, start_stack, set(accept), by

    def moves(self, q, a, X):
        return self.delta.get((q, a, X), [])

    def run(self, w, limit=20000, trace=False):
        """Breadth-first search over IDs (state, remaining input, stack as a tuple, top first). Returns
        (accepted, number of IDs explored, path of IDs to acceptance if trace)."""
        start = (self.start, 0, (self.z0,))
        prev, todo, seen = {start: None}, deque([start]), 0
        while todo and seen < limit:
            idd = todo.popleft()
            seen += 1
            q, i, st = idd
            done = (i == len(w)) and ((self.by == "final" and q in self.accept) or (self.by == "empty" and not st))
            if done:
                path = []
                while idd is not None:
                    path.append(idd)
                    idd = prev[idd]
                return True, seen, [self.show(x, w) for x in reversed(path)] if trace else None
            if not st:
                continue
            X, rest = st[0], st[1:]
            opts = [("", i)] + ([(w[i], i + 1)] if i < len(w) else [])
            for a, j in opts:
                for p, push in self.moves(q, a, X):
                    new = (p, j, tuple(push) + rest)
                    if len(new[2]) > len(w) + 2 * len(self.states) + 8:
                        continue                        # bound the stack so that the search stops
                    if new not in prev:
                        prev[new] = idd
                        todo.append(new)
        return False, seen, None

    def accepts(self, w):
        return self.run(w)[0]

    @staticmethod
    def show(idd, w):
        q, i, st = idd
        rest = w[i:] if isinstance(w, str) else " ".join(w[i:])
        stack = "".join(st) if all(len(s) == 1 for s in st) else " ".join(st)
        return f"({q}, {rest or 'ε'}, {stack or 'ε'})"


def from_grammar(g):
    """The one-state PDA of Lecture 13 for a grammar: on epsilon, replace a nonterminal A on top by the body of a
    production of A (expand); on an input symbol a, pop a from the top (match). It accepts by empty stack. Input
    and stack symbols are the grammar's symbols, so the input is a list of terminals."""
    delta = {}
    for a, r in g.prods:
        delta.setdefault(("q", "", a), []).append(("q", tuple(r)))
    for t in sorted(g.terminals):
        delta.setdefault(("q", t, t), []).append(("q", ()))
    return PDA(["q"], delta, "q", g.start, by="empty")
