"""python3 -m flc.mini FILE.mini [--tokens | --ast | --ir | --opt | --asm | --run]  (default --run)

--tokens  the tokens, one a line          --ast  the syntax tree after type checking
--ir      the three-address code          --opt  the optimised three-address code
--asm     RISC-V assembly                 --run  compile to RISC-V and run on the simulator
"""
import sys

from . import tokenize, front, show, to_ir, ir_text, to_asm, run_asm, CompileError


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    path = argv[0]
    mode = argv[1] if len(argv) > 1 else "--run"
    src = open(path, encoding="utf-8").read()
    try:
        if mode == "--tokens":
            for t in tokenize(src):
                print(f"{t.line}:{t.col}\t{t.kind}\t{t.text}")
        elif mode == "--ast":
            print(show(front(src)))
        elif mode == "--ir":
            print(ir_text(to_ir(src)))
        elif mode == "--opt":
            print(ir_text(to_ir(src, optimise=True)))
        elif mode == "--asm":
            print(to_asm(src))
        elif mode == "--run":
            out, steps = run_asm(to_asm(src))
            print("\n".join(out))
        else:
            print(__doc__)
            return 2
    except CompileError as e:
        for m in e.errors:
            print(f"{path}: {m}", file=sys.stderr)
        return 1
    except Exception as e:                       # a lexical error, or an error at run time
        print(f"{path}: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
