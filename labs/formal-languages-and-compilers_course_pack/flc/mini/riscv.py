"""The back end of Mini (Lectures 43 and 44): register allocation by graph colouring, RISC-V code generation by
choosing instruction patterns over the three-address code, and a simulator for the RISC-V instructions used.

Registers: the variables and temporaries of a function are coloured with the callee-saved registers s1 to s11
(k colours, 11 by default), so their values survive calls; names that cannot be coloured are spilled to the
stack frame. t0, t1 and t2 are scratch registers; arguments travel in a0 to a7 and the result in a0 (the RISC-V
calling convention). print uses the system calls of the RARS simulator: a7 = 1 prints the integer in a0,
a7 = 11 prints the character in a0, a7 = 10 exits.
"""
from .ir import blocks, BINOPS, wrap32
from .dataflow import liveness, live_after

SREGS = [f"s{i}" for i in range(1, 12)]
ARGS = [f"a{i}" for i in range(8)]


# ---------------------------------------------------------------------- register allocation
def interference(f):
    """The interference graph: two names interfere if one is defined where the other is live (a copy x = y does
    not make x and y interfere). Returns (nodes, edges as a set of frozensets, cost of each node)."""
    bs = blocks(f)
    IN, OUT, _ = liveness(bs)
    nodes, edges, cost = [], set(), {}

    def node(x):
        if x not in cost:
            cost[x] = 0
            nodes.append(x)
    for p in f.params:
        node(p)
    # the parameters are all defined on entry: they interfere with each other and with what is live there
    entry_live = set(IN[bs[0].name]) | set(f.params) if bs else set(f.params)
    for p in f.params:
        for q in entry_live:
            if q != p:
                node(q)
                edges.add(frozenset((p, q)))
    for b in bs:
        after = live_after(b, OUT[b.name])
        for i, live in zip(b.code, after):
            for x in i.uses() + i.defs():
                node(x)
                cost[x] += 1
            for d in i.defs():
                for v in live:
                    if v != d and not (i.op == "mov" and i.a == v):
                        node(v)
                        edges.add(frozenset((d, v)))
    return nodes, edges, cost


def colour(nodes, edges, k, trace=None, cost=None):
    """Chaitin-Briggs colouring: simplify (remove a node of degree < k and push it); if none, push the node with
    the lowest cost / degree as a possible spill; then select colours popping the stack. cost maps a node to its
    spill cost (default 1 for every node). Returns (colours, spilled): colours maps a node to 0 .. k-1; spilled
    lists the nodes that got no colour."""
    cost = cost or {}
    adj = {n: set() for n in nodes}
    for e in edges:
        a, b = tuple(e)
        adj[a].add(b)
        adj[b].add(a)
    left, stack = set(nodes), []
    deg = lambda n: len(adj[n] & left)
    while left:
        easy = [n for n in nodes if n in left and deg(n) < k]
        if easy:
            n = easy[0]
            how = "simplify"
        else:
            n = min((x for x in nodes if x in left), key=lambda x: (cost.get(x, 1) / max(deg(x), 1), nodes.index(x)))
            how = "spill candidate"
        if trace is not None:
            trace.append(f"{how}: {n} (degree {deg(n)})")
        stack.append(n)
        left.discard(n)
    colours, spilled = {}, []
    while stack:
        n = stack.pop()
        used = {colours[m] for m in adj[n] if m in colours}
        free = [c for c in range(k) if c not in used]
        if free:
            colours[n] = free[0]
        else:
            spilled.append(n)
        if trace is not None:
            trace.append(f"select: {n} -> " + (f"colour {free[0]}" if free else "spilled"))
    return colours, spilled


def allocate(f, k=len(SREGS), trace=None):
    """Registers for a function's names: {name: 's1' .. or None (spilled)}, and the spilled names."""
    nodes, edges, cost = interference(f)
    cols, spilled = colour(nodes, edges, k, trace, cost)
    return {n: (SREGS[c] if n in cols else None) for n, c in [(n, cols.get(n)) for n in nodes]}, spilled


# ---------------------------------------------------------------------- code generation
BRANCH = {"<": "blt", ">=": "bge", "==": "beq", "!=": "bne", ">": "bgt", "<=": "ble"}


class CodeGen:
    def __init__(self, f, k=len(SREGS)):
        self.f = f
        self.reg, self.spilled = allocate(f, k)
        self.slots = {}
        used = sorted({r for r in self.reg.values() if r}, key=lambda r: int(r[1:]))
        self.saved = ["ra"] + used
        for n in self.spilled:
            self.slots[n] = 4 * (len(self.saved) + len(self.slots))
        size = 4 * (len(self.saved) + len(self.slots))
        self.frame = (size + 15) // 16 * 16
        self.out = []
        self.L = lambda lab: f"{f.name}.{lab}"

    def emit(self, s):
        self.out.append("    " + s)

    def home(self, x):
        return self.reg.get(x)

    def load(self, x, scratch):
        """The register that holds operand x, loading a constant or a spilled name into scratch."""
        if isinstance(x, int):
            if x == 0:
                return "zero"
            self.emit(f"li {scratch}, {x}")
            return scratch
        r = self.home(x)
        if r:
            return r
        self.emit(f"lw {scratch}, {self.slots[x]}(sp)")
        return scratch

    def dest(self, x):
        return self.home(x) or "t0"

    def store(self, x, r):
        if not self.home(x):
            self.emit(f"sw {r}, {self.slots[x]}(sp)")

    def gen(self):
        f = self.f
        self.out.append(f"{f.name}:")
        self.emit(f"addi sp, sp, -{self.frame}")
        for k, r in enumerate(self.saved):
            self.emit(f"sw {r}, {4 * k}(sp)")
        for k, p in enumerate(f.params):
            if self.home(p):
                self.emit(f"mv {self.home(p)}, {ARGS[k]}")
            elif p in self.slots:
                self.emit(f"sw {ARGS[k]}, {self.slots[p]}(sp)")
        params = []
        for i in f.code:
            o = i.op
            if o == "label":
                self.out.append(f"{self.L(i.label)}:")
            elif o == "mov":
                d = self.dest(i.dst)
                if isinstance(i.a, int):
                    self.emit(f"li {d}, {i.a}")
                else:
                    s = self.load(i.a, "t1")
                    if s != d:
                        self.emit(f"mv {d}, {s}")
                self.store(i.dst, d)
            elif o == "neg":
                s = self.load(i.a, "t1")
                d = self.dest(i.dst)
                self.emit(f"neg {d}, {s}")
                self.store(i.dst, d)
            elif o == "not":
                s = self.load(i.a, "t1")
                d = self.dest(i.dst)
                self.emit(f"seqz {d}, {s}")
                self.store(i.dst, d)
            elif o in BINOPS:
                self.binop(i)
            elif o == "goto":
                self.emit(f"j {self.L(i.label)}")
            elif o == "if":
                a = self.load(i.a, "t1")
                b = self.load(i.b, "t2")
                self.emit(f"{BRANCH[i.rel]} {a}, {b}, {self.L(i.label)}")
            elif o == "param":
                params.append(i.a)
            elif o == "call":
                args, params = params[len(params) - i.n:], params[:len(params) - i.n]
                for k, a in enumerate(args):
                    if isinstance(a, int):
                        self.emit(f"li {ARGS[k]}, {a}")
                    elif self.home(a):
                        self.emit(f"mv {ARGS[k]}, {self.home(a)}")
                    else:
                        self.emit(f"lw {ARGS[k]}, {self.slots[a]}(sp)")
                self.emit(f"call {i.a}")
                if i.dst:
                    d = self.dest(i.dst)
                    self.emit(f"mv {d}, a0")
                    self.store(i.dst, d)
            elif o == "ret":
                if isinstance(i.a, int):
                    self.emit(f"li a0, {i.a}")
                else:
                    self.emit(f"mv a0, {self.load(i.a, 't1')}")
                self.emit(f"j {self.L('exit')}")
            elif o == "print":
                if isinstance(i.a, int):
                    self.emit(f"li a0, {i.a}")
                else:
                    self.emit(f"mv a0, {self.load(i.a, 't1')}")
                self.emit("li a7, 1")
                self.emit("ecall")
                self.emit("li a0, 10")
                self.emit("li a7, 11")
                self.emit("ecall")
        self.out.append(f"{self.L('exit')}:")
        for k, r in enumerate(self.saved):
            self.emit(f"lw {r}, {4 * k}(sp)")
        self.emit(f"addi sp, sp, {self.frame}")
        self.emit("ret")
        return self.out

    def binop(self, i):
        """Patterns (tiles) for x = a op b: an immediate form when b is a small constant (addi, slti, ...), the
        register form otherwise; comparisons become slt, xori, seqz and snez."""
        op, a, b = i.op, i.a, i.b
        d = self.dest(i.dst)
        if op == "-" and isinstance(b, int) and -2048 < b <= 2048:
            op, b = "+", -b
        if op == "+" and isinstance(a, int) and not isinstance(b, int):
            a, b = b, a
        if op == "+" and isinstance(b, int) and -2048 <= b < 2048:
            self.emit(f"addi {d}, {self.load(a, 't1')}, {b}")
        elif op in ("+", "-", "*", "/", "%"):
            ra, rb = self.load(a, "t1"), self.load(b, "t2")
            self.emit(f"{ {'+': 'add', '-': 'sub', '*': 'mul', '/': 'div', '%': 'rem'}[op]} {d}, {ra}, {rb}")
        elif op == "<" and isinstance(b, int) and -2048 <= b < 2048:
            self.emit(f"slti {d}, {self.load(a, 't1')}, {b}")
        else:
            ra, rb = self.load(a, "t1"), self.load(b, "t2")
            if op == "<":
                self.emit(f"slt {d}, {ra}, {rb}")
            elif op == ">":
                self.emit(f"slt {d}, {rb}, {ra}")
            elif op == "<=":
                self.emit(f"slt {d}, {rb}, {ra}")
                self.emit(f"xori {d}, {d}, 1")
            elif op == ">=":
                self.emit(f"slt {d}, {ra}, {rb}")
                self.emit(f"xori {d}, {d}, 1")
            elif op in ("==", "!="):
                self.emit(f"sub {d}, {ra}, {rb}")
                self.emit(f"{'seqz' if op == '==' else 'snez'} {d}, {d}")
        self.store(i.dst, d)


def generate(funcs, k=len(SREGS)):
    """Assembly text for a program ({name: Function}): a start-up routine that calls main and exits, then each
    function."""
    out = ["    .text", "    .globl _start", "_start:", "    call main", "    li a7, 10", "    ecall"]
    for f in funcs.values():
        out += CodeGen(f, k).gen()
    # a peephole pass over the assembly: a jump to the very next line is dropped
    out = [x for n, x in enumerate(out)
           if not (x.startswith("    j ") and n + 1 < len(out) and out[n + 1] == x[6:] + ":")]
    return "\n".join(out)


# ---------------------------------------------------------------------- the simulator
ABI = ["zero", "ra", "sp", "gp", "tp", "t0", "t1", "t2", "s0", "s1", "a0", "a1", "a2", "a3", "a4", "a5", "a6", "a7",
       "s2", "s3", "s4", "s5", "s6", "s7", "s8", "s9", "s10", "s11", "t3", "t4", "t5", "t6"]


class SimError(Exception):
    pass


def simulate(asm, max_steps=10 ** 7, stats=None):
    """Run the assembly text from _start. Returns (printed text, instructions executed). If a dict stats is given,
    it receives the number of calls, the greatest depth of calls, the deepest stack (bytes below the start) and the
    number of loads and stores."""
    prog, labels = [], {}
    for line in asm.splitlines():
        line = line.split("#")[0].strip()
        if not line or line.startswith("."):
            continue
        if line.endswith(":"):
            labels[line[:-1]] = len(prog)
            continue
        op, _, rest = line.partition(" ")
        args = [x.strip() for x in rest.split(",")] if rest else []
        prog.append((op, args))
    R = {r: 0 for r in ABI}
    R["sp"] = 0x7FFFFFF0
    R["ra"] = -1
    mem, out, pc, steps = {}, [], labels["_start"], 0
    sp0, depth = R["sp"], 0
    if stats is not None:
        stats.update(calls=0, max_depth=0, stack_bytes=0, loads=0, stores=0)

    def val(r):
        return 0 if r == "zero" else R[r]

    def setr(r, v):
        if r != "zero":
            R[r] = wrap32(v)

    def addr(s):
        off, base = s[:-1].split("(")
        return val(base) + int(off)

    def div(x, y, rem):
        if y == 0:
            return x if rem else -1                    # RISC-V: no trap on division by zero
        q = abs(x) // abs(y) * (1 if (x >= 0) == (y >= 0) else -1)
        return x - q * y if rem else q
    while True:
        if pc == -1:
            raise SimError("returned from _start")
        if not 0 <= pc < len(prog):
            raise SimError(f"pc out of range: {pc}")
        steps += 1
        if steps > max_steps:
            raise SimError("too many steps")
        op, a = prog[pc]
        pc += 1
        if op == "li":
            setr(a[0], int(a[1]))
        elif op == "mv":
            setr(a[0], val(a[1]))
        elif op == "neg":
            setr(a[0], -val(a[1]))
        elif op in ("add", "sub", "mul", "div", "rem", "slt", "xor", "and", "or"):
            x, y = val(a[1]), val(a[2])
            r = {"add": lambda: x + y, "sub": lambda: x - y, "mul": lambda: x * y,
                 "div": lambda: div(x, y, False), "rem": lambda: div(x, y, True), "slt": lambda: int(x < y),
                 "xor": lambda: x ^ y, "and": lambda: x & y, "or": lambda: x | y}[op]()
            setr(a[0], r)
        elif op in ("addi", "slti", "xori", "andi", "ori"):
            x, imm = val(a[1]), int(a[2])
            setr(a[0], {"addi": x + imm, "slti": int(x < imm), "xori": x ^ imm, "andi": x & imm, "ori": x | imm}[op])
            if stats is not None and a[0] == "sp":
                stats["stack_bytes"] = max(stats["stack_bytes"], sp0 - R["sp"])
        elif op == "seqz":
            setr(a[0], int(val(a[1]) == 0))
        elif op == "snez":
            setr(a[0], int(val(a[1]) != 0))
        elif op == "lw":
            setr(a[0], mem.get(addr(a[1]), 0))
            if stats is not None:
                stats["loads"] += 1
        elif op == "sw":
            mem[addr(a[1])] = val(a[0])
            if stats is not None:
                stats["stores"] += 1
        elif op in ("beq", "bne", "blt", "bge", "bgt", "ble"):
            x, y = val(a[0]), val(a[1])
            if {"beq": x == y, "bne": x != y, "blt": x < y, "bge": x >= y, "bgt": x > y, "ble": x <= y}[op]:
                pc = labels[a[2]]
        elif op == "j":
            pc = labels[a[0]]
        elif op == "call":
            R["ra"] = pc
            pc = labels[a[0]]
            depth += 1
            if stats is not None:
                stats["calls"] += 1
                stats["max_depth"] = max(stats["max_depth"], depth)
        elif op == "ret":
            pc = R["ra"]
            depth -= 1
        elif op == "ecall":
            if R["a7"] == 1:
                out.append(str(R["a0"]))
            elif R["a7"] == 11:
                out.append(chr(R["a0"]))
            elif R["a7"] == 10:
                return "".join(out), steps
            else:
                raise SimError(f"unknown system call {R['a7']}")
        else:
            raise SimError(f"unknown instruction {op}")
