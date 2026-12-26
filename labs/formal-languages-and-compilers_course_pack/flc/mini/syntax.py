"""The front end of Mini: the lexer (made by the lexer generator from the token definitions), the syntax tree, and
a recursive-descent parser with precedence climbing for expressions and panic-mode error recovery.

Mini, the teaching language of the course:

    program -> func*                         stmt -> 'let' ID ':' type '=' expr ';'
    func    -> 'func' ID '(' params? ')'             | ID '=' expr ';'
               ':' type block                        | 'if' expr block ('else' (block | if-stmt))?
    params  -> ID ':' type (',' ID ':' type)*        | 'while' expr block
    type    -> 'int' | 'bool'                         | 'return' expr ';'
    block   -> '{' stmt* '}'                          | 'print' '(' expr ')' ';'
                                                      | expr ';'
    expr: || (lowest), &&, == !=, < <= > >= (neither associative), + -, * / %, unary - and ! (highest);
    primaries: integers, true, false, names, calls f(e, ...), parenthesised expressions. Comments: // to the end
    of the line.
"""
from dataclasses import dataclass, field
from typing import List, Optional

from ..lexgen import Lexer, LexError, Token

KEYWORDS = ["func", "let", "if", "else", "while", "return", "print", "true", "false", "int", "bool"]
OPERATORS = ["==", "!=", "<=", ">=", "&&", "||", "+", "-", "*", "/", "%", "<", ">", "=", "!",
             "(", ")", "{", "}", ",", ";", ":"]


def _esc(s):
    return "".join("\\" + c if c in "|*+?()[]\\" else c for c in s)


TOKEN_SPECS = ([(k, k) for k in KEYWORDS]
               + [("ID", "[A-Za-z_][A-Za-z0-9_]*"), ("NUM", "[0-9]+")]
               + [(op, _esc(op)) for op in OPERATORS]
               + [("COMMENT", "//[^\\n]*"), ("WS", "[ \\t\\n]+")])

_LEXER = None


def lexer():
    global _LEXER
    if _LEXER is None:
        _LEXER = Lexer(TOKEN_SPECS, skip={"COMMENT", "WS"})
    return _LEXER


def tokenize(src):
    return lexer().tokens(src)


# ---------------------------------------------------------------------- the syntax tree
@dataclass
class Node:
    line: int = field(default=0, kw_only=True)


@dataclass
class Num(Node):
    value: int


@dataclass
class Bool(Node):
    value: bool


@dataclass
class Var(Node):
    name: str


@dataclass
class Unary(Node):
    op: str
    e: Node


@dataclass
class Binary(Node):
    op: str
    l: Node
    r: Node


@dataclass
class Call(Node):
    name: str
    args: List[Node]


@dataclass
class Let(Node):
    name: str
    type: str
    e: Node


@dataclass
class Assign(Node):
    name: str
    e: Node


@dataclass
class If(Node):
    cond: Node
    then: List[Node]
    els: Optional[List[Node]]


@dataclass
class While(Node):
    cond: Node
    body: List[Node]


@dataclass
class Return(Node):
    e: Node


@dataclass
class Print(Node):
    e: Node


@dataclass
class ExprStmt(Node):
    e: Node


@dataclass
class Func(Node):
    name: str
    params: list
    ret: str
    body: List[Node]


@dataclass
class Program(Node):
    funcs: List[Func]


def show(n, indent=""):
    """The syntax tree as indented text (Lecture 11: the abstract syntax tree, not the parse tree)."""
    nxt = indent + "  "
    if isinstance(n, Program):
        return "\n".join(show(f, indent) for f in n.funcs)
    if isinstance(n, Func):
        ps = ", ".join(f"{a}: {t}" for a, t in n.params)
        return f"{indent}Func {n.name}({ps}): {n.ret}\n" + "\n".join(show(s, nxt) for s in n.body)
    if isinstance(n, Let):
        return f"{indent}Let {n.name}: {n.type}\n{show(n.e, nxt)}"
    if isinstance(n, Assign):
        return f"{indent}Assign {n.name}\n{show(n.e, nxt)}"
    if isinstance(n, If):
        s = f"{indent}If\n{show(n.cond, nxt)}\n{indent}Then\n" + "\n".join(show(x, nxt) for x in n.then)
        if n.els is not None:
            s += f"\n{indent}Else\n" + "\n".join(show(x, nxt) for x in n.els)
        return s
    if isinstance(n, While):
        return f"{indent}While\n{show(n.cond, nxt)}\n{indent}Do\n" + "\n".join(show(x, nxt) for x in n.body)
    if isinstance(n, Return):
        return f"{indent}Return\n{show(n.e, nxt)}"
    if isinstance(n, Print):
        return f"{indent}Print\n{show(n.e, nxt)}"
    if isinstance(n, ExprStmt):
        return f"{indent}ExprStmt\n{show(n.e, nxt)}"
    if isinstance(n, Binary):
        return f"{indent}{n.op}\n{show(n.l, nxt)}\n{show(n.r, nxt)}"
    if isinstance(n, Unary):
        return f"{indent}{n.op}\n{show(n.e, nxt)}"
    if isinstance(n, Call):
        return f"{indent}Call {n.name}" + "".join("\n" + show(a, nxt) for a in n.args)
    if isinstance(n, Num):
        return f"{indent}{n.value}"
    if isinstance(n, Bool):
        return f"{indent}{'true' if n.value else 'false'}"
    if isinstance(n, Var):
        return f"{indent}{n.name}"
    if n is None:
        return f"{indent}<error>"                # a part the parser could not read (error recovery)
    raise TypeError(n)


def expr_text(n):
    """An expression in fully parenthesised form: ((a + b) * c)."""
    if isinstance(n, Binary):
        return f"({expr_text(n.l)} {n.op} {expr_text(n.r)})"
    if isinstance(n, Unary):
        return f"({n.op}{expr_text(n.e)})"
    if isinstance(n, Call):
        return f"{n.name}(" + ", ".join(expr_text(a) for a in n.args) + ")"
    if isinstance(n, Num):
        return str(n.value)
    if isinstance(n, Bool):
        return "true" if n.value else "false"
    if n is None:
        return "<error>"
    return n.name


# ---------------------------------------------------------------------- the parser
# precedence climbing: (level, associativity) of each binary operator; comparisons do not associate
BINARY = {"||": (1, "left"), "&&": (2, "left"), "==": (3, "none"), "!=": (3, "none"),
          "<": (4, "none"), "<=": (4, "none"), ">": (4, "none"), ">=": (4, "none"),
          "+": (5, "left"), "-": (5, "left"), "*": (6, "left"), "/": (6, "left"), "%": (6, "left")}


class ParseError(Exception):
    pass


class Parser:
    def __init__(self, tokens, max_errors=10):
        last = tokens[-1] if tokens else Token("EOF", "", 1, 1)
        self.t = list(tokens) + [Token("EOF", "end of input", last.line, last.col + len(last.text))]
        self.i, self.errors, self.max_errors = 0, [], max_errors

    def peek(self, k=0):
        return self.t[min(self.i + k, len(self.t) - 1)]

    def at(self, *kinds):
        return self.peek().kind in kinds

    def advance(self):
        tok = self.peek()
        self.i += 1
        return tok

    def expect(self, kind, what=None):
        if self.at(kind):
            return self.advance()
        tok = self.peek()
        self.error(tok, f"expected {what or repr(kind)}, found {tok.text!r}")

    def error(self, tok, msg):
        self.errors.append(f"line {tok.line}:{tok.col}: {msg}")
        if len(self.errors) >= self.max_errors:
            raise ParseError("too many errors")
        raise _Sync()

    def synchronise(self):
        """Panic mode: skip tokens up to and including a ';', or up to a '}' or a keyword that starts a
        statement, then go on parsing."""
        while not self.at("EOF"):
            if self.at(";"):
                self.advance()
                return
            if self.at("}", "let", "if", "while", "return", "print", "func"):
                return
            self.advance()

    # program and functions
    def program(self):
        funcs = []
        while not self.at("EOF"):
            try:
                funcs.append(self.func())
            except _Sync:
                self.synchronise()
                while not self.at("func", "EOF"):
                    self.advance()
        return Program(funcs, line=1)

    def func(self):
        start = self.expect("func", "'func'")
        name = self.expect("ID", "a function name").text
        self.expect("(", "'('")
        params = []
        if not self.at(")"):
            while True:
                p = self.expect("ID", "a parameter name").text
                self.expect(":", "':'")
                params.append((p, self.type()))
                if not self.at(","):
                    break
                self.advance()
        self.expect(")", "')'")
        self.expect(":", "':' and a return type")
        ret = self.type()
        return Func(name, params, ret, self.block(), line=start.line)

    def type(self):
        if self.at("int", "bool"):
            return self.advance().kind
        tok = self.peek()
        self.error(tok, f"expected a type (int or bool), found {tok.text!r}")

    def block(self):
        self.expect("{", "'{'")
        stmts = []
        while not self.at("}", "EOF"):
            try:
                stmts.append(self.stmt())
            except _Sync:
                self.synchronise()
        self.expect("}", "'}'")
        return stmts

    def stmt(self):
        tok = self.peek()
        if self.at("let"):
            self.advance()
            name = self.expect("ID", "a variable name").text
            self.expect(":", "':'")
            ty = self.type()
            self.expect("=", "'='")
            e = self.expr()
            self.expect(";", "';' after the declaration")
            return Let(name, ty, e, line=tok.line)
        if self.at("ID") and self.peek(1).kind == "=":
            name = self.advance().text
            self.advance()
            e = self.expr()
            self.expect(";", "';' after the assignment")
            return Assign(name, e, line=tok.line)
        if self.at("if"):
            return self.if_stmt()
        if self.at("while"):
            self.advance()
            cond = self.expr()
            return While(cond, self.block(), line=tok.line)
        if self.at("return"):
            self.advance()
            e = self.expr()
            self.expect(";", "';' after the return value")
            return Return(e, line=tok.line)
        if self.at("print"):
            self.advance()
            self.expect("(", "'(' after print")
            e = self.expr()
            self.expect(")", "')'")
            self.expect(";", "';' after print(...)")
            return Print(e, line=tok.line)
        e = self.expr()
        self.expect(";", "';' after the expression")
        return ExprStmt(e, line=tok.line)

    def if_stmt(self):
        tok = self.advance()
        cond = self.expr()
        then = self.block()
        els = None
        if self.at("else"):
            self.advance()
            els = [self.if_stmt()] if self.at("if") else self.block()
        return If(cond, then, els, line=tok.line)

    # expressions by precedence climbing
    def expr(self, min_level=1):
        left = self.unary()
        while self.peek().kind in BINARY and BINARY[self.peek().kind][0] >= min_level:
            op = self.advance()
            level, assoc = BINARY[op.kind]
            right = self.expr(level + 1)              # left-associative and non-associative: a tighter level
            left = Binary(op.kind, left, right, line=op.line)
            if assoc == "none" and self.peek().kind in BINARY and BINARY[self.peek().kind][0] == level:
                bad = self.peek()
                self.error(bad, f"{op.kind!r} and {bad.kind!r} cannot be chained; use parentheses")
        return left

    def unary(self):
        if self.at("-", "!"):
            op = self.advance()
            return Unary(op.kind, self.unary(), line=op.line)
        return self.primary()

    def primary(self):
        tok = self.peek()
        if self.at("NUM"):
            self.advance()
            return Num(int(tok.text), line=tok.line)
        if self.at("true", "false"):
            self.advance()
            return Bool(tok.kind == "true", line=tok.line)
        if self.at("ID"):
            self.advance()
            if self.at("("):
                self.advance()
                args = []
                if not self.at(")"):
                    args.append(self.expr())
                    while self.at(","):
                        self.advance()
                        args.append(self.expr())
                self.expect(")", "')' after the arguments")
                return Call(tok.text, args, line=tok.line)
            return Var(tok.text, line=tok.line)
        if self.at("("):
            self.advance()
            e = self.expr()
            self.expect(")", "')'")
            return e
        self.error(tok, f"expected an expression, found {tok.text!r}")


class _Sync(Exception):
    """Raised after an error is recorded, caught where the parser can resynchronise."""


def parse(src):
    """(program, errors): the syntax tree and the list of syntax errors (empty if none)."""
    try:
        toks = tokenize(src)
    except LexError as e:
        return None, [str(e)]
    p = Parser(toks)
    try:
        prog = p.program()
    except ParseError:
        return None, p.errors
    return (prog if not p.errors else None), p.errors
