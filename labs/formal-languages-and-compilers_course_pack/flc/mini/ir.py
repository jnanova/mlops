"""Three-address code for Mini (Lecture 39), its interpreter, and basic blocks and flow graphs (Lecture 41).

An instruction is an Instr with an operation and its operands; operands are names (variables and temporaries
t1, t2, ...) or integer constants. The forms, as printed:

    x = y            x = y op z  (op: + - * / % < <= > >= == !=)    x = -y    x = !y
    L1:              goto L1     if y relop z goto L1               param y   x = call f, n
    return y         print y

Booleans are the integers 1 (true) and 0 (false). Conditions are translated into jumps (short-circuit code):
a && b jumps to the false exit as soon as a is false.
"""
from .syntax import (Num, Bool, Var, Unary, Binary, Call, Let, Assign, If, While, Return, Print, ExprStmt)

NEG = {"<": ">=", "<=": ">", ">": "<=", ">=": "<", "==": "!=", "!=": "=="}
RELOPS = set(NEG)


class Instr:
    def __init__(self, op, dst=None, a=None, b=None, rel=None, label=None, n=None):
        self.op, self.dst, self.a, self.b, self.rel, self.label, self.n = op, dst, a, b, rel, label, n

    def __repr__(self):
        return str(self)

    def __str__(self):
        o = self.op
        if o == "mov":
            return f"{self.dst} = {self.a}"
        if o in ("neg", "not"):
            return f"{self.dst} = {'-' if o == 'neg' else '!'}{self.a}"
        if o == "label":
            return f"{self.label}:"
        if o == "goto":
            return f"goto {self.label}"
        if o == "if":
            return f"if {self.a} {self.rel} {self.b} goto {self.label}"
        if o == "param":
            return f"param {self.a}"
        if o == "call":
            return f"{self.dst} = call {self.a}, {self.n}" if self.dst else f"call {self.a}, {self.n}"
        if o == "ret":
            return f"return {self.a}"
        if o == "print":
            return f"print {self.a}"
        return f"{self.dst} = {self.a} {o} {self.b}"

    def uses(self):
        """The names this instruction reads."""
        if self.op in ("mov", "neg", "not", "param", "ret", "print"):
            xs = [self.a]
        elif self.op == "if" or self.op in BINOPS:
            xs = [self.a, self.b]
        else:
            xs = []
        return [x for x in xs if isinstance(x, str)]

    def defs(self):
        return [self.dst] if self.dst is not None and self.op != "label" else []

    def copy(self, **kw):
        i = Instr(self.op, self.dst, self.a, self.b, self.rel, self.label, self.n)
        for k, v in kw.items():
            setattr(i, k, v)
        return i


BINOPS = {"+", "-", "*", "/", "%", "<", "<=", ">", ">=", "==", "!="}


class Function:
    def __init__(self, name, params, code):
        self.name, self.params, self.code = name, params, code

    def text(self):
        out = [f"function {self.name}({', '.join(self.params)})"]
        for i in self.code:
            out.append(("" if i.op == "label" else "    ") + str(i))
        return "\n".join(out)


# ---------------------------------------------------------------------- translation
class Gen:
    def __init__(self):
        self.code, self.nt, self.nl = [], 0, 0

    def temp(self):
        self.nt += 1
        return f"t{self.nt}"

    def newlabel(self):
        self.nl += 1
        return f"L{self.nl}"

    def emit(self, *a, **kw):
        self.code.append(Instr(*a, **kw))

    def func(self, f):
        self.code, self.nt, self.nl = [], 0, 0
        for s in f.body:
            self.stmt(s)
        return Function(f.name, f.ir_params, self.code)

    def stmt(self, s):
        if isinstance(s, Let) or isinstance(s, Assign):
            self.assign(s.ir, s.e)
        elif isinstance(s, If):
            lfalse = self.newlabel()
            self.cond_false(s.cond, lfalse)
            for x in s.then:
                self.stmt(x)
            if s.els is None:
                self.emit("label", label=lfalse)
            else:
                lend = self.newlabel()
                self.emit("goto", label=lend)
                self.emit("label", label=lfalse)
                for x in s.els:
                    self.stmt(x)
                self.emit("label", label=lend)
        elif isinstance(s, While):
            ltop, lend = self.newlabel(), self.newlabel()
            self.emit("label", label=ltop)
            self.cond_false(s.cond, lend)
            for x in s.body:
                self.stmt(x)
            self.emit("goto", label=ltop)
            self.emit("label", label=lend)
        elif isinstance(s, Return):
            self.emit("ret", a=self.expr(s.e))
        elif isinstance(s, Print):
            self.emit("print", a=self.expr(s.e))
        elif isinstance(s, ExprStmt):
            if isinstance(s.e, Call):
                self.call(s.e, want=False)
            else:
                self.expr(s.e)

    def assign(self, name, e):
        """x = e: the last instruction of e's code writes x directly, so no extra copy is made."""
        before = len(self.code)
        v = self.expr(e)
        last = self.code[-1] if len(self.code) > before else None
        if last is not None and last.dst == v and isinstance(v, str) and v.startswith("t") and v[1:].isdigit() \
                and last.op != "label":
            last.dst = name
            self.nt -= 1 if v == f"t{self.nt}" else 0
        else:
            self.emit("mov", dst=name, a=v)

    def expr(self, e):
        """Emit code for e and return the operand that holds its value (a name or a constant)."""
        if isinstance(e, Num):
            return e.value
        if isinstance(e, Bool):
            return 1 if e.value else 0
        if isinstance(e, Var):
            return e.ir
        if isinstance(e, Unary):
            if e.op == "!" and _is_cond(e.e):
                return self.bool_value(e)
            a = self.expr(e.e)
            t = self.temp()
            self.emit("neg" if e.op == "-" else "not", dst=t, a=a)
            return t
        if isinstance(e, Binary):
            if e.op in ("&&", "||"):
                return self.bool_value(e)
            a = self.expr(e.l)
            b = self.expr(e.r)
            t = self.temp()
            self.emit(e.op, dst=t, a=a, b=b)
            return t
        if isinstance(e, Call):
            return self.call(e, want=True)
        raise TypeError(e)

    def call(self, e, want):
        args = [self.expr(a) for a in e.args]
        for a in args:
            self.emit("param", a=a)
        t = self.temp() if want else None
        self.emit("call", dst=t, a=e.name, n=len(args))
        return t

    def bool_value(self, e):
        """t = 0; if e is false goto L; t = 1; L:   (the value of a condition with && || !)."""
        t, l = self.temp(), self.newlabel()
        self.emit("mov", dst=t, a=0)
        self.cond_false(e, l)
        self.emit("mov", dst=t, a=1)
        self.emit("label", label=l)
        return t

    def cond_false(self, e, lfalse):
        """Jump to lfalse if e is false; fall through if it is true."""
        if isinstance(e, Bool):
            if not e.value:
                self.emit("goto", label=lfalse)
        elif isinstance(e, Binary) and e.op in RELOPS:
            a, b = self.expr(e.l), self.expr(e.r)
            self.emit("if", a=a, b=b, rel=NEG[e.op], label=lfalse)
        elif isinstance(e, Binary) and e.op == "&&":
            self.cond_false(e.l, lfalse)
            self.cond_false(e.r, lfalse)
        elif isinstance(e, Binary) and e.op == "||":
            ltrue = self.newlabel()
            self.cond_true(e.l, ltrue)
            self.cond_false(e.r, lfalse)
            self.emit("label", label=ltrue)
        elif isinstance(e, Unary) and e.op == "!":
            self.cond_true(e.e, lfalse)
        else:
            v = self.expr(e)
            self.emit("if", a=v, b=0, rel="==", label=lfalse)

    def cond_true(self, e, ltrue):
        """Jump to ltrue if e is true; fall through if it is false."""
        if isinstance(e, Bool):
            if e.value:
                self.emit("goto", label=ltrue)
        elif isinstance(e, Binary) and e.op in RELOPS:
            a, b = self.expr(e.l), self.expr(e.r)
            self.emit("if", a=a, b=b, rel=e.op, label=ltrue)
        elif isinstance(e, Binary) and e.op == "||":
            self.cond_true(e.l, ltrue)
            self.cond_true(e.r, ltrue)
        elif isinstance(e, Binary) and e.op == "&&":
            lfalse = self.newlabel()
            self.cond_false(e.l, lfalse)
            self.cond_true(e.r, ltrue)
            self.emit("label", label=lfalse)
        elif isinstance(e, Unary) and e.op == "!":
            self.cond_false(e.e, ltrue)
        else:
            v = self.expr(e)
            self.emit("if", a=v, b=0, rel="!=", label=ltrue)


def _is_cond(e):
    return isinstance(e, Binary) and (e.op in RELOPS or e.op in ("&&", "||")) or \
        (isinstance(e, Unary) and e.op == "!")


def translate(prog):
    """{function name: Function} for a checked program."""
    g = Gen()
    return {f.name: g.func(f) for f in prog.funcs}


# ---------------------------------------------------------------------- the interpreter
class RunError(Exception):
    pass


def _arith(op, x, y):
    if op == "+":
        return x + y
    if op == "-":
        return x - y
    if op == "*":
        return x * y
    if op in ("/", "%"):
        if y == 0:
            raise RunError("division by zero")
        q = abs(x) // abs(y) * (1 if (x >= 0) == (y >= 0) else -1)   # truncation, as RISC-V div and rem
        return q if op == "/" else x - q * y
    return int({"<": x < y, "<=": x <= y, ">": x > y, ">=": x >= y, "==": x == y, "!=": x != y}[op])


def wrap32(v):
    """The integer as a 32-bit two's complement value (the machine's arithmetic)."""
    v &= 0xFFFFFFFF
    return v - (1 << 32) if v & 0x80000000 else v


def run(funcs, entry="main", max_steps=10 ** 7):
    """Interpret the three-address code. Returns (printed lines, instructions executed). Arithmetic is on 32-bit
    integers, as on the target machine."""
    out, steps = [], [0]

    def call(name, args, depth):
        if depth > 2000:
            raise RunError("call stack too deep")
        f = funcs[name]
        env = dict(zip(f.params, args))
        labels = {i.label: k for k, i in enumerate(f.code) if i.op == "label"}
        pc, params = 0, []

        def val(x):
            if isinstance(x, int):
                return x
            if x not in env:
                raise RunError(f"{name}: {x} used before it is given a value")
            return env[x]
        while pc < len(f.code):
            i = f.code[pc]
            pc += 1
            steps[0] += 1
            if steps[0] > max_steps:
                raise RunError("too many steps")
            o = i.op
            if o == "label":
                steps[0] -= 1                                # labels are not executed
            elif o == "mov":
                env[i.dst] = val(i.a)
            elif o == "neg":
                env[i.dst] = wrap32(-val(i.a))
            elif o == "not":
                env[i.dst] = int(val(i.a) == 0)
            elif o in BINOPS:
                env[i.dst] = wrap32(_arith(o, val(i.a), val(i.b)))
            elif o == "goto":
                pc = labels[i.label]
            elif o == "if":
                if _arith(i.rel, val(i.a), val(i.b)):
                    pc = labels[i.label]
            elif o == "param":
                params.append(val(i.a))
            elif o == "call":
                args, params = params[len(params) - i.n:], params[:len(params) - i.n]
                r = call(i.a, args, depth + 1)
                if i.dst:
                    env[i.dst] = r
            elif o == "ret":
                return val(i.a)
            elif o == "print":
                out.append(str(val(i.a)))
        raise RunError(f"{name} ended without a return")
    call(entry, [], 0)
    return out, steps[0]


# ---------------------------------------------------------------------- basic blocks and flow graphs
class Block:
    def __init__(self, name, code):
        self.name, self.code, self.succ, self.pred = name, code, [], []


def blocks(f):
    """Split a function's code into basic blocks (leaders: the first instruction, every label, every instruction
    after a jump or return) and link them into a flow graph. Returns the list of blocks, entry first; B0 is the
    entry block."""
    code = f.code
    leaders = {0}
    for k, i in enumerate(code):
        if i.op == "label":
            leaders.add(k)
        if i.op in ("goto", "if", "ret") and k + 1 < len(code):
            leaders.add(k + 1)
    ls = sorted(x for x in leaders if x < len(code))
    bs = []
    for n, (s, e) in enumerate(zip(ls, ls[1:] + [len(code)])):
        bs.append(Block(f"B{n + 1}", code[s:e]))
    lab = {b.code[0].label: b for b in bs if b.code and b.code[0].op == "label"}
    for k, b in enumerate(bs):
        last = b.code[-1] if b.code else None
        nxt = bs[k + 1] if k + 1 < len(bs) else None
        if last is not None and last.op == "goto":
            b.succ = [lab[last.label]]
        elif last is not None and last.op == "ret":
            b.succ = []
        elif last is not None and last.op == "if":
            b.succ = [lab[last.label]] + ([nxt] if nxt and nxt is not lab[last.label] else [])
        else:
            b.succ = [nxt] if nxt else []
    for b in bs:
        for s in b.succ:
            s.pred.append(b)
    return bs


def flow_text(bs):
    out = []
    for b in bs:
        out.append(f"{b.name}:  (to {', '.join(s.name for s in b.succ) or 'exit'})")
        for i in b.code:
            out.append("    " + str(i))
    return "\n".join(out)


def from_blocks(f, bs):
    return Function(f.name, f.params, [i for b in bs for i in b.code])
