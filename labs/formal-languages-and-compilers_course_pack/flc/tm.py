"""Turing machines (Unit 3): a simulator for machines with one or more tapes, a library of the machines of the
lectures, and a small enumeration of machines that shows why running a machine cannot decide whether it halts.

A k-tape machine's transitions are {(state, (s1, ..., sk)): (new state, (w1, ..., wk), (m1, ..., mk))} with moves
"L", "R" or "S" (stay). A one-tape machine may use plain symbols: {(state, s): (new state, w, m)}. The blank is "_".
"""
BLANK = "_"


class TM:
    def __init__(self, delta, start, accept="qacc", reject="qrej", tapes=1, name="M"):
        self.k, self.start, self.acc, self.rej, self.name = tapes, start, accept, reject, name
        self.delta = {}
        for (q, s), (p, w, m) in delta.items():
            if tapes == 1 and not isinstance(s, tuple):
                s, w, m = (s,), (w,), (m,)
            self.delta[(q, s)] = (p, w, m)

    def run(self, w, max_steps=10 ** 6, trace=False):
        """Run on input w (on tape 1). Returns (result, steps, tapes, configurations if trace), where result is
        'accept', 'reject' or 'running' (stopped at max_steps). A missing transition rejects."""
        tapes = [dict(enumerate(w)) if i == 0 else {} for i in range(self.k)]
        heads, q, steps, confs = [0] * self.k, self.start, 0, []
        while True:
            if trace:
                confs.append(self.config(q, tapes[0], heads[0]))
            if q == self.acc:
                return "accept", steps, self._tapes(tapes), confs
            if q == self.rej:
                return "reject", steps, self._tapes(tapes), confs
            if steps >= max_steps:
                return "running", steps, self._tapes(tapes), confs
            syms = tuple(t.get(h, BLANK) for t, h in zip(tapes, heads))
            move = self.delta.get((q, syms))
            if move is None:
                q = self.rej
                steps += 1
                continue
            p, ws, ms = move
            for i in range(self.k):
                tapes[i][heads[i]] = ws[i]
                heads[i] = max(0, heads[i] + {"L": -1, "R": 1, "S": 0}[ms[i]])   # the left end holds the head
            q = p
            steps += 1

    @staticmethod
    def _tapes(tapes):
        out = []
        for t in tapes:
            cells = [i for i, s in t.items() if s != BLANK]
            out.append("".join(t.get(i, BLANK) for i in range(min(cells), max(cells) + 1)) if cells else "")
        return out

    @staticmethod
    def config(q, tape, head):
        """The configuration u q v of Lecture 19: the tape left of the head, the state, the tape from the head."""
        hi = max([i for i, s in tape.items() if s != BLANK] + [head])
        u = "".join(tape.get(i, BLANK) for i in range(head))
        v = "".join(tape.get(i, BLANK) for i in range(head, hi + 1)).rstrip(BLANK) or BLANK
        return f"{u} {q} {v}".strip()

    def accepts(self, w, max_steps=10 ** 6):
        return self.run(w, max_steps)[0] == "accept"

    def table(self):
        rows = []
        for (q, s), (p, w, m) in self.delta.items():
            rows.append(f"δ({q}, {','.join(s)}) = ({p}, {','.join(w)}, {','.join(m)})")
        return "\n".join(rows)


# ---------------------------------------------------------------------- the machines of the lectures
def zeros_ones():
    """{0^n 1^n : n >= 0} on one tape: cross off a 0 and the matching 1, return, repeat (O(n^2) steps)."""
    d = {
        ("q0", "0"): ("q1", "X", "R"), ("q0", "Y"): ("q3", "Y", "R"), ("q0", "_"): ("qacc", "_", "R"),
        ("q1", "0"): ("q1", "0", "R"), ("q1", "Y"): ("q1", "Y", "R"), ("q1", "1"): ("q2", "Y", "L"),
        ("q2", "0"): ("q2", "0", "L"), ("q2", "Y"): ("q2", "Y", "L"), ("q2", "X"): ("q0", "X", "R"),
        ("q3", "Y"): ("q3", "Y", "R"), ("q3", "_"): ("qacc", "_", "R"),
    }
    return TM(d, "q0", name="M_01")


def zeros_ones_2tape():
    """{0^n 1^n} on two tapes: mark the left end of tape 2 with $, copy the 0s to tape 2, then match each 1
    against one copied 0, moving left on tape 2 (O(n) steps)."""
    d = {("s", (x, "_")): ("q0", (x, "$"), ("S", "R")) for x in "01_"}
    d.update({
        ("q0", ("0", "_")): ("q0", ("0", "0"), ("R", "R")),     # copy a 0
        ("q0", ("1", "_")): ("q1", ("1", "_"), ("S", "L")),     # the first 1: go back to the last 0
        ("q0", ("_", "_")): ("z", ("_", "_"), ("S", "L")),      # no 1s: accept only if no 0s either
        ("z", ("_", "$")): ("qacc", ("_", "$"), ("S", "S")),
        ("q1", ("1", "0")): ("q1", ("1", "0"), ("R", "L")),     # match a 1 with a 0
        ("q1", ("_", "$")): ("qacc", ("_", "$"), ("S", "S")),   # both used up together
    })
    return TM(d, "s", tapes=2, name="M_01_2tape")


def increment():
    """Binary increment: the tape holds a number in binary (most significant bit first); the machine adds 1 and
    accepts (a transducer). The head cannot see the left end of the tape, so the machine first marks the first cell
    (A for a 1, B for a 0) and restores it at the end. If every digit is 1, the answer is one cell longer: 1 and
    then zeros."""
    d = {
        ("s", "1"): ("r1", "A", "R"), ("s", "0"): ("r", "B", "R"), ("s", "_"): ("qacc", "1", "S"),
        ("r1", "1"): ("r1", "1", "R"), ("r1", "0"): ("r", "0", "R"), ("r1", "_"): ("z", "0", "L"),
        ("z", "1"): ("z", "0", "L"), ("z", "A"): ("qacc", "1", "S"),            # all ones: 1 followed by zeros
        ("r", "0"): ("r", "0", "R"), ("r", "1"): ("r", "1", "R"), ("r", "_"): ("c", "_", "L"),
        ("c", "1"): ("c", "0", "L"), ("c", "0"): ("h", "1", "L"), ("c", "B"): ("qacc", "1", "S"),
        ("h", "0"): ("h", "0", "L"), ("h", "1"): ("h", "1", "L"),               # carry done: back to the mark
        ("h", "A"): ("qacc", "1", "S"), ("h", "B"): ("qacc", "0", "S"),
    }
    return TM(d, "s", name="M_inc")


def copy_check():
    """{w#w : w in {0,1}*}: zig-zag across the #, crossing off matching symbols (Sipser's machine M1)."""
    d = {}
    for b in "01":
        o = "1" if b == "0" else "0"
        d[("q1", b)] = (f"m{b}", "x", "R")                      # remember b, cross it off
        for c in "01":
            d[(f"m{b}", c)] = (f"m{b}", c, "R")                 # move right to the #
        d[(f"m{b}", "#")] = (f"f{b}", "#", "R")
        d[(f"f{b}", "x")] = (f"f{b}", "x", "R")                 # skip crossed symbols
        d[(f"f{b}", b)] = ("back", "x", "L")                    # match: cross off
        d[(f"f{b}", o)] = ("qrej", o, "R")
    for c in "01x":
        d[("back", c)] = ("back", c, "L")
    d[("back", "#")] = ("back2", "#", "L")
    for c in "01":
        d[("back2", c)] = ("back2", c, "L")
    d[("back2", "x")] = ("q1", "x", "R")
    d[("q1", "#")] = ("chk", "#", "R")
    d[("chk", "x")] = ("chk", "x", "R")
    d[("chk", "_")] = ("qacc", "_", "R")
    return TM(d, "q1", name="M_w#w")


def all_small_machines(n_states=2, symbols="01"):
    """Every one-tape machine with n_states working states over the symbols ('0' is the blank here) whose
    transitions write a symbol, move L or R and go to a working state or halt ('H'). Yields (name, TM)."""
    import itertools
    states = [chr(ord("A") + i) for i in range(n_states)]
    keys = [(q, s) for q in states for s in symbols]
    choices = [(p, w, m) for p in states + ["H"] for w in symbols for m in "LR"]
    for k, combo in enumerate(itertools.product(choices, repeat=len(keys))):
        d = {key: c for key, c in zip(keys, combo)}
        yield k, d


def run_small(d, max_steps, blank="0"):
    """Run a small machine of all_small_machines on a blank tape (two-way infinite). Returns (halted, steps,
    number of 1s written)."""
    tape, h, q, steps = {}, 0, "A", 0
    while q != "H" and steps < max_steps:
        p, w, m = d[(q, tape.get(h, blank))]
        tape[h] = w
        h += 1 if m == "R" else -1
        q = p
        steps += 1
    return q == "H", steps, sum(1 for v in tape.values() if v == "1")
