Formal Languages and Compiler Design: the course pack
=====================================================

This pack holds the Python programs that the notes run: every construction of the course (finite automata,
regular expressions, a lexer generator, grammars and parsers, pushdown automata, Turing machines, satisfiability
and the reductions between NP-complete problems) and Mini, a small compiler from a teaching language to RISC-V
with a simulator to run the result.

What you need: Python 3.11 or later. Nothing else: the package uses only the standard library.

Install: unpack the archive and work in its folder, or put the folder on PYTHONPATH:

    tar xzf formal-languages-and-compilers_course_pack.tar.gz
    cd formal-languages-and-compilers_course_pack
    python3 -m unittest -q              # the tests: every module, and every example program

Try it:

    python3 -m flc.mini examples/gcd.mini            # compile Euclid's algorithm to RISC-V and run it
    python3 -m flc.mini examples/gcd.mini --tokens   # the tokens; also --ast, --ir, --opt and --asm

    python3
    >>> from flc import regex
    >>> print(regex.to_dfa("(a|b)*abb").table())

The modules
-----------
flc/fa.py           DFAs and NFAs, the subset construction, products, minimisation, equivalence
flc/regex.py        regular expressions: parser, Thompson's construction, state elimination, two matchers
flc/lexgen.py       the lexer generator (longest match, priority by order)
flc/grammar.py      grammars: FIRST and FOLLOW, Chomsky normal form, CYK, LL(1), LR(0), SLR(1), LR(1), LALR(1)
flc/pda.py          pushdown automata, and the PDA of a grammar
flc/tm.py           Turing machines with one or more tapes, and the machines of the lectures
flc/sat.py          CNF formulas, a verifier, brute force, DPLL, 2SAT, CNF to 3CNF, Tseitin, self-reducibility
flc/reductions.py   3SAT to CLIQUE, INDEPENDENT-SET, VERTEX-COVER, SUBSET-SUM and 3-COLOURING; verifiers;
                    exact solvers for small instances; approximation and fixed-parameter algorithms
flc/mini/           the Mini compiler: syntax.py (lexer, syntax tree, parser), check.py (scopes and types),
                    ir.py (three-address code, interpreter, flow graphs), dataflow.py, opt.py, riscv.py
                    (register allocation, code generation, simulator)
examples/           Mini programs
tests/              the tests (python3 -m unittest)

The programs are for learning: they favour clear code over speed, and the exact solvers are exponential, as the
course explains. MIT licence (LICENSE).
