"""The tests of the course pack: python3 -m unittest -q (from the pack's folder)."""
import glob
import itertools
import os
import unittest

from flc import fa, regex, lexgen, grammar, pda, tm, sat, reductions
from flc import mini

HERE = os.path.dirname(os.path.abspath(__file__))
EXAMPLES = os.path.join(HERE, "..", "examples")


def strings(alphabet, n):
    for k in range(n + 1):
        for t in itertools.product(alphabet, repeat=k):
            yield "".join(t)


class Automata(unittest.TestCase):
    def test_regex_to_minimal_dfa(self):
        d = regex.to_dfa("(a|b)*abb")
        self.assertEqual(len(d.states), 4)
        for w in strings("ab", 7):
            self.assertEqual(d.accepts(w), w.endswith("abb"))

    def test_state_elimination_round_trip(self):
        d = regex.to_dfa("(a|b)*abb")
        back = regex.to_dfa(regex.from_dfa(d), "ab")
        self.assertEqual(d.equivalent(back), (True, None))

    def test_subset_construction_worst_case(self):
        for n in range(1, 7):
            self.assertEqual(len(fa.nth_from_end_nfa(n).to_dfa().minimize()[0].states), 2 ** n)

    def test_product_and_complement(self):
        even_a = regex.to_dfa("(b*ab*a)*b*", "ab")
        ends_b = regex.to_dfa("(a|b)*b", "ab")
        both = fa.product(even_a, ends_b, "and")
        for w in strings("ab", 6):
            self.assertEqual(both.accepts(w), w.count("a") % 2 == 0 and w.endswith("b"))
            self.assertEqual(ends_b.complement().accepts(w), not w.endswith("b"))

    def test_backtracking_agrees(self):
        for r in ["(a|ab)*b", "a*b*a", "(a*)*b"]:
            for w in strings("ab", 6):
                self.assertEqual(regex.backtrack_match(r, w)[0], regex.matches(r, w))


class Lexing(unittest.TestCase):
    def test_longest_match_and_priority(self):
        lx = lexgen.Lexer([("IF", "if"), ("ID", "[a-z]+"), ("NUM", "[0-9]+"), ("WS", "[ ]+")], skip={"WS"})
        self.assertEqual([(t.kind, t.text) for t in lx.tokens("if iffy 42")],
                         [("IF", "if"), ("ID", "iffy"), ("NUM", "42")])
        with self.assertRaises(lexgen.LexError):
            lx.tokens("if $")


class Grammars(unittest.TestCase):
    G = "E -> E + T | T\nT -> T * F | F\nF -> ( E ) | id"

    def test_ll1_after_left_recursion(self):
        g = grammar.Grammar(self.G).remove_left_recursion()
        self.assertEqual(g.ll1_table()[1], {})
        t = g.ll1_parse("id + id * id".split())
        self.assertEqual(grammar.yield_of(t), "id + id * id".split())

    def test_lr_tables(self):
        g = grammar.Grammar(self.G)
        sizes = {}
        for kind in ("lr0", "slr", "lr1", "lalr"):
            act, gt, conf, n = g.lr_table(kind)
            sizes[kind] = (n, len(conf))
        self.assertEqual(sizes, {"lr0": (12, 2), "slr": (12, 0), "lr1": (22, 0), "lalr": (12, 0)})

    def test_cnf_cyk(self):
        g = grammar.Grammar("S -> a S b | ε").to_cnf()
        for w in strings("ab", 8):
            n = len(w) // 2
            self.assertEqual(g.cyk(list(w))[0], w == "a" * n + "b" * n and len(w) % 2 == 0)

    def test_ambiguity(self):
        g = grammar.Grammar("E -> E + E | E * E | ( E ) | id")
        self.assertEqual(g.count_trees("id + id * id + id".split()), 5)

    def test_pda_of_grammar(self):
        p = pda.from_grammar(grammar.Grammar("S -> ( S ) S | ε"))
        for w in strings("()", 6):
            depth, ok = 0, True
            for c in w:
                depth += 1 if c == "(" else -1
                ok &= depth >= 0
            self.assertEqual(p.accepts(list(w)), ok and depth == 0)


class Machines(unittest.TestCase):
    def test_turing_machines(self):
        m, m2, c = tm.zeros_ones(), tm.zeros_ones_2tape(), tm.copy_check()
        for w in strings("01", 6):
            n = len(w) // 2
            want = w == "0" * n + "1" * n and len(w) % 2 == 0
            self.assertEqual(m.accepts(w), want)
            self.assertEqual(m2.accepts(w), want)
        for a in strings("01", 3):
            for b in strings("01", 3):
                self.assertEqual(c.accepts(a + "#" + b), a == b)
        self.assertEqual(tm.increment().run("1011")[2], ["1100"])


class Complexity(unittest.TestCase):
    def test_dpll_and_reductions(self):
        for seed in range(25):
            f = sat.random_3cnf(4, [3, 4, 5, 6, 8][seed % 5], seed)
            s = sat.brute_force(f)[0] is not None
            self.assertEqual(sat.dpll(f) is not None, s)
            G, k, _ = reductions.three_sat_to_clique(f)
            self.assertEqual(reductions.has_clique(G, k), s)
            nums, t, _ = reductions.three_sat_to_subset_sum(f)
            self.assertEqual(reductions.subset_sum_dp(nums, t)[0] is not None, s)
            self.assertEqual(reductions.three_colouring(reductions.three_sat_to_three_colouring(f)) is not None, s)

    def test_two_sat_and_3cnf(self):
        for seed in range(30):
            import random
            rng = random.Random(seed)
            f = [[rng.choice([1, -1]) * rng.randint(1, 4), rng.choice([1, -1]) * rng.randint(1, 4)]
                 for _ in range(rng.randint(2, 9))]
            self.assertEqual(sat.two_sat(f) is not None, sat.brute_force(f)[0] is not None)
            g, _ = sat.to_3cnf([[1, 2, 3, 4, 5], [-1, -3]] + f)
            self.assertEqual(sat.brute_force(g)[0] is not None,
                             sat.brute_force([[1, 2, 3, 4, 5], [-1, -3]] + f)[0] is not None)


class Compiler(unittest.TestCase):
    def test_examples_agree_at_every_stage(self):
        files = sorted(glob.glob(os.path.join(EXAMPLES, "*.mini")))
        self.assertTrue(files)
        for path in files:
            with open(path, encoding="utf-8") as fh:
                src = fh.read()
            out0, _ = mini.run_ir(mini.to_ir(src))
            out1, _ = mini.run_ir(mini.to_ir(src, optimise=True))
            out2, _ = mini.run_asm(mini.to_asm(src))
            out3, _ = mini.run_asm(mini.to_asm(src, k=3))
            self.assertEqual(out0, out1, path)
            self.assertEqual(out0, out2, path)
            self.assertEqual(out0, out3, path)

    def test_errors(self):
        with self.assertRaises(mini.CompileError):
            mini.front("func main(): int { let x: int = true; return x; }")
        with self.assertRaises(mini.CompileError):
            mini.front("func main(): int { return 1 }")


if __name__ == "__main__":
    unittest.main()
