"""Semantic analysis of Mini (Lectures 37 and 38): symbol tables with nested scopes, name resolution, and type
checking by the rules below. It annotates every expression with its type (attribute .ty) and every variable with a
unique name for the intermediate code (attribute .ir), since an inner block may declare a name again.

Type rules (Lecture 38):
    n : int      true, false : bool      x : T if x is declared with type T in an enclosing scope
    e1 op e2 : int   for op in + - * / %, if e1 : int and e2 : int
    e1 op e2 : bool  for op in < <= > >=, if e1 : int and e2 : int
    e1 op e2 : bool  for op in == !=, if e1 : T and e2 : T
    e1 op e2 : bool  for op in && ||, if e1 : bool and e2 : bool
    -e : int if e : int        !e : bool if e : bool
    f(e1, ..., en) : R if f : (T1, ..., Tn) -> R and each ei : Ti
Statements: the condition of if and while is bool; let and assignment need the type of the variable; return needs
the function's return type; print takes int or bool. Every function must return on every path; main(): int must
exist.
"""
from .syntax import (Num, Bool, Var, Unary, Binary, Call, Let, Assign, If, While, Return, Print, ExprStmt)

ARITH = {"+", "-", "*", "/", "%"}
ORDER = {"<", "<=", ">", ">="}
EQUAL = {"==", "!="}
LOGIC = {"&&", "||"}


class Scope:
    """One level of the symbol table: a dict of names, and the enclosing scope."""

    def __init__(self, parent=None):
        self.names, self.parent = {}, parent

    def lookup(self, name):
        s = self
        while s is not None:
            if name in s.names:
                return s.names[name]
            s = s.parent
        return None


class Checker:
    def __init__(self):
        self.errors, self.funcs = [], {}

    def err(self, node, msg):
        self.errors.append(f"line {node.line}: {msg}")

    def program(self, prog):
        for f in prog.funcs:
            if f.name in self.funcs:
                self.err(f, f"function {f.name} is defined twice")
            self.funcs[f.name] = ([t for _, t in f.params], f.ret)
        if "main" not in self.funcs:
            self.errors.append("line 1: there is no function main")
        elif self.funcs["main"] != ([], "int"):
            self.err(next(f for f in prog.funcs if f.name == "main"), "main must be declared as main(): int")
        for f in prog.funcs:
            self.func(f)
        return self.errors

    def func(self, f):
        self.ret, self.counts = f.ret, {}
        scope = Scope()
        for p, t in f.params:
            if p in scope.names:
                self.err(f, f"parameter {p} of {f.name} is declared twice")
            scope.names[p] = (t, self.fresh(p))
        f.ir_params = [scope.names[p][1] for p, _ in f.params]
        self.block(f.body, Scope(scope))
        if not returns(f.body):
            self.err(f, f"function {f.name} may reach its end without a return")

    def fresh(self, name):
        """A unique name for the intermediate code: x, then x.2, x.3 for later declarations of x."""
        k = self.counts.get(name, 0) + 1
        self.counts[name] = k
        return name if k == 1 else f"{name}.{k}"

    def block(self, stmts, scope):
        for s in stmts:
            self.stmt(s, scope)

    def stmt(self, s, scope):
        if isinstance(s, Let):
            t = self.expr(s.e, scope)
            if s.name in scope.names:
                self.err(s, f"{s.name} is already declared in this block")
            if t and t != s.type:
                self.err(s, f"{s.name} is declared {s.type} but is given a value of type {t}")
            scope.names[s.name] = (s.type, self.fresh(s.name))
            s.ir = scope.names[s.name][1]
        elif isinstance(s, Assign):
            t = self.expr(s.e, scope)
            info = scope.lookup(s.name)
            if info is None:
                self.err(s, f"{s.name} is not declared")
            else:
                s.ir = info[1]
                if t and t != info[0]:
                    self.err(s, f"cannot assign a value of type {t} to {s.name}, which is {info[0]}")
        elif isinstance(s, If):
            self.cond(s.cond, scope, "if")
            self.block(s.then, Scope(scope))
            if s.els is not None:
                self.block(s.els, Scope(scope))
        elif isinstance(s, While):
            self.cond(s.cond, scope, "while")
            self.block(s.body, Scope(scope))
        elif isinstance(s, Return):
            t = self.expr(s.e, scope)
            if t and t != self.ret:
                self.err(s, f"return of {'an' if t == 'int' else 'a'} {t} value from a function declared to return {self.ret}")
        elif isinstance(s, Print):
            self.expr(s.e, scope)
        elif isinstance(s, ExprStmt):
            self.expr(s.e, scope)

    def cond(self, e, scope, where):
        t = self.expr(e, scope)
        if t and t != "bool":
            self.err(e, f"the condition of {where} must be bool, not {t}")

    def expr(self, e, scope):
        """The type of e (also stored as e.ty), or None after an error inside e."""
        t = self._expr(e, scope)
        e.ty = t
        return t

    def _expr(self, e, scope):
        if isinstance(e, Num):
            return "int"
        if isinstance(e, Bool):
            return "bool"
        if isinstance(e, Var):
            info = scope.lookup(e.name)
            if info is None:
                self.err(e, f"{e.name} is not declared")
                return None
            e.ir = info[1]
            return info[0]
        if isinstance(e, Unary):
            t = self.expr(e.e, scope)
            want = "int" if e.op == "-" else "bool"
            if t and t != want:
                self.err(e, f"operator {e.op} needs {'an' if want == 'int' else 'a'} {want} operand, not {t}")
                return None
            return want if t else None
        if isinstance(e, Binary):
            a, b = self.expr(e.l, scope), self.expr(e.r, scope)
            if a is None or b is None:
                return None
            if e.op in ARITH or e.op in ORDER:
                if a != "int" or b != "int":
                    self.err(e, f"operator {e.op} needs int operands, not {a} and {b}")
                    return None
                return "int" if e.op in ARITH else "bool"
            if e.op in EQUAL:
                if a != b:
                    self.err(e, f"operator {e.op} compares values of one type, not {a} and {b}")
                    return None
                return "bool"
            if a != "bool" or b != "bool":
                self.err(e, f"operator {e.op} needs bool operands, not {a} and {b}")
                return None
            return "bool"
        if isinstance(e, Call):
            ts = [self.expr(a, scope) for a in e.args]
            if e.name not in self.funcs:
                self.err(e, f"function {e.name} is not defined")
                return None
            params, ret = self.funcs[e.name]
            if len(params) != len(ts):
                self.err(e, f"{e.name} takes {len(params)} argument(s), not {len(ts)}")
            else:
                for k, (p, t) in enumerate(zip(params, ts), 1):
                    if t and t != p:
                        self.err(e, f"argument {k} of {e.name} must be {p}, not {t}")
            return ret
        raise TypeError(e)


def returns(stmts):
    """True if every path through the statements ends in a return (a conservative test: loops are assumed to
    end without returning, since whether they do is undecidable in general)."""
    for s in stmts:
        if isinstance(s, Return):
            return True
        if isinstance(s, If) and s.els is not None and returns(s.then) and returns(s.els):
            return True
    return False


def check(prog):
    """The list of semantic errors (empty if the program is well typed)."""
    return Checker().program(prog)
