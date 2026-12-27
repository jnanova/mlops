"""Mini: a compiler for a small teaching language, phase by phase.

    from flc import mini
    src = mini.example("fact")        # the source of examples/fact.mini (or any Mini program as a string)
    prog = mini.front(src)            # tokens -> syntax tree -> checked tree (raises CompileError with messages)
    funcs = mini.to_ir(src)           # {name: Function} of three-address code; optimise=True optimises it
    out, steps = mini.run_ir(funcs)   # interpret the three-address code
    asm = mini.to_asm(src)            # RISC-V assembly (optimised, registers allocated by graph colouring)
    out, steps = mini.run_asm(asm)    # run it on the course's RISC-V simulator (stats={} counts calls, stack)

From the command line:  python3 -m flc.mini FILE.mini [--tokens|--ast|--ir|--opt|--asm|--run]
"""
from . import syntax, check as _check, ir, opt, riscv, dataflow
from .syntax import tokenize, parse, show


class CompileError(Exception):
    def __init__(self, errors):
        super().__init__("\n".join(errors))
        self.errors = errors


def front(src):
    prog, errs = parse(src)
    if errs:
        raise CompileError(errs)
    errs = _check.check(prog)
    if errs:
        raise CompileError(errs)
    return prog


def to_ir(src, optimise=False, stats=None):
    funcs = ir.translate(front(src))
    if optimise:
        funcs = {n: opt.optimise(f, stats) for n, f in funcs.items()}
    return funcs


def ir_text(funcs):
    return "\n".join(f.text() for f in funcs.values())


def run_ir(funcs):
    out, steps = ir.run(funcs)
    return out, steps


def to_asm(src, optimise=True, k=11):
    return riscv.generate(to_ir(src, optimise), k)


def example(name):
    """The source text of examples/NAME.mini in the course library (for instance example("fact"))."""
    import os
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "examples", name + ".mini")
    with open(path, encoding="utf-8") as f:
        return f.read()


def run_asm(asm, stats=None):
    text, steps = riscv.simulate(asm, stats=stats)
    return text.split("\n")[:-1] if text else [], steps
