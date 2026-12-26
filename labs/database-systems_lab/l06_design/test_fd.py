"""Tests of Lab 6: fd.py and spellings.sql. Run: make test (or python3 test_fd.py).
The expected answers come from small brute-force versions written here, from textbook examples, and from pandas."""
import itertools
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, report  # noqa: E402
import labdb  # noqa: E402
import pandas as pd  # noqa: E402
import fd  # noqa: E402

A = fd.attrs


def cl(X, F):                                     # the closure, by the definition: a fixed point
    Z = frozenset(X)
    while True:
        W = Z.union(*[R for L, R in F if L <= Z])
        if W == Z:
            return Z
        Z = W


def subsets(S, proper=False):
    S = sorted(S)
    return [frozenset(c) for k in range(len(S) + (0 if proper else 1)) for c in itertools.combinations(S, k)]


def equivalent(F, G):
    return all(Y <= cl(X, G) for X, Y in F) and all(Y <= cl(X, F) for X, Y in G)


def brute_keys(R, F):
    sk = [K for K in subsets(R) if cl(K, F) >= R]
    return sorted([K for K in sk if not any(J < K for J in sk)], key=sorted)


def brute_bcnf(S, F):                             # every subset X of S: X+ cut to S adds nothing, or X is a superkey
    return all((cl(X, F) & S) <= X or cl(X, F) >= S for X in subsets(S))


def brute_3nf(S, F):
    prime = frozenset().union(*brute_keys(S, [(X, cl(X, F) & S) for X in subsets(S)]))
    return all(cl(X, F) >= S or ((cl(X, F) & S) - X) <= prime for X in subsets(S))


def random_fds(R, rng, n):
    R = sorted(R)
    return [(frozenset(rng.sample(R, rng.choice([1, 1, 2]))), frozenset(rng.sample(R, 1))) for _ in range(n)]


df = pd.DataFrame({"a": [1, 1, 2, 2, None, None], "b": ["x", "x", "y", "y", "p", "q"],
                   "c": ["u", "u", "v", None, "w", "w"]})
# 6.1
check_eq(fd.holds(df, ["a"], ["b"]), True, "a -> b (the NULL rows of a are left out)")
check_eq(fd.holds(df, ["a"], ["c"]), False, "a -> c fails: 'v' and NULL disagree")
check_eq(fd.holds(df, ["b"], ["a"]), True, "b -> a")
check_eq(fd.holds(df, ["c"], ["b"]), False, "c -> b fails on 'w'")
check_eq(fd.holds(df, ["a", "c"], ["b"]), True, "two columns on the left")
check_eq(fd.holds(df.iloc[4:], ["a"], ["b"]), True, "nothing to compare: it holds")
conn = labdb.connect()
W = fd.wide(conn)
conn.rollback()
check_eq((fd.holds(W, ["food_subgroup"], ["food_group"]), fd.holds(W, ["brand_key"], ["brand"]),
          fd.holds(W, ["tag"], ["name", "e_number", "additive_class"]), fd.holds(W, ["e_number"], ["tag"])),
         (True, False, True, False), "on the data: subgroup -> group, not brand_key -> brand, tag -> ..., not E -> tag")

# 6.2, 6.3: a textbook example, then random ones against brute force
F = fd.parse("A -> B C; C D -> E; B -> D; E -> A")
R = A("A B C D E")
check_eq(fd.closure(A("B"), F), A("B D"), "B+ = BD")
check_eq(fd.closure(A("A"), F), R, "A+ = ABCDE")
check_eq(fd.keys(R, F), [A("A"), A("B C"), A("C D"), A("E")], "the keys of R(A,B,C,D,E): A, BC, CD, E")
rng = random.Random(402)
ok_cl = ok_keys = True
for _ in range(150):
    R6 = A("A B C D E F")
    G = random_fds(R6, rng, rng.randint(2, 7))
    for X in subsets(R6)[::5]:
        ok_cl &= fd.closure(X, G) == cl(X, G)
    ok_keys &= fd.keys(R6, G) == brute_keys(R6, G)
check(ok_cl, "closure: 150 random FD sets")
check(ok_keys, "keys: 150 random FD sets against every subset")
check_eq(fd.keys(A("A B C"), []), [A("A B C")], "no FDs: the key is everything")

# 6.4
check_eq(fd.minimal_cover(fd.parse("A -> B C; B -> C; A -> B; A B -> C")), fd.order(fd.parse("A -> B; B -> C")),
         "{A -> BC, B -> C, A -> B, AB -> C} has the cover {A -> B, B -> C}")
check_eq(fd.minimal_cover(fd.parse("A B -> C; A -> B")), fd.order(fd.parse("A -> B; A -> C")),
         "B is extraneous in AB -> C")
ok = True
for _ in range(150):
    G = random_fds(A("A B C D E F"), rng, rng.randint(2, 8))
    M = fd.minimal_cover(G)
    ok &= equivalent(G, M)
    ok &= all(len(Y) == 1 and not Y <= X for X, Y in M)
    ok &= all(not (Y <= cl(X - {b}, M)) for X, Y in M if len(X) > 1 for b in X)
    ok &= all(not (Y <= cl(X, [g for g in M if g != (X, Y)])) for X, Y in M)
check(ok, "minimal cover: equivalent, single right sides, no extraneous attribute, no redundant FD (150 sets)")

# 6.5
R3, F3 = A("A B C"), fd.parse("A B -> C; C -> B")
check_eq(fd.bcnf(R3, F3), [A("A C"), A("B C")], "R(A,B,C), AB -> C, C -> B: AC and BC")
ok = True
for _ in range(80):
    R6 = A("A B C D E F")
    G = random_fds(R6, rng, rng.randint(2, 6))
    D = fd.bcnf(R6, G)
    ok &= all(brute_bcnf(P, G) for P in D) and frozenset().union(*D) == R6
check(ok, "bcnf: every part in BCNF, every attribute kept (80 random sets)")
FW = fd.parse(fd.RULES)
RW = frozenset(W.columns)
DW = fd.bcnf(RW, FW)
check_eq(DW, [A("additive_class e_number name tag"), A("brand brand_key"), A("brand code food_subgroup nova_group "
                                                                                "product_name"),
              A("code tag"), A("food_group food_subgroup")], "the wide table: five tables")

# 6.6
check_eq(fd.lossless(R3, fd.parse("A -> B"), [A("A B"), A("A C")]), True, "AB, AC with A -> B: lossless")
check_eq(fd.lossless(R3, fd.parse("A -> B"), [A("A B"), A("B C")]), False, "AB, BC with A -> B: lossy")
check_eq(fd.lossless(R, F, [A("A B C"), A("A D E")]), True, "ABC, ADE: A is a key of ABC, lossless")
check_eq(fd.lossless(R, F, [A("A B C"), A("C D E")]), False, "ABC, CDE: C determines neither, lossy")
check_eq(fd.lossless(R, F, [A("A B"), A("B D"), A("C D E")]), False, "AB, BD, CDE: lossy")
check_eq(fd.lossless(R, F, [A("A B"), A("A C"), A("B D"), A("C D E")]), True, "AB, AC, BD, CDE: lossless (chase)")
check_eq(fd.lossless(R, F, [A("A B"), A("C D"), A("D E")]), False, "AB, CD, DE: lossy")
ok = True
for _ in range(150):
    R5 = A("A B C D E")
    G = random_fds(R5, rng, rng.randint(1, 5))
    cut = rng.sample(sorted(R5), rng.randint(1, 3))
    P1 = frozenset(rng.sample(sorted(R5), rng.randint(2, 4))) | frozenset(cut[:1])
    P2 = (R5 - P1) | frozenset(cut)
    I = P1 & P2
    want = cl(I, G) >= P1 or cl(I, G) >= P2               # the test for two parts
    ok &= fd.lossless(R5, G, [P1, P2]) == want
check(ok, "two parts: lossless exactly when the common attributes determine one part (150 cases)")
check(fd.lossless(RW, FW, DW), "the five tables of the wide table join back to it")

# 6.7
check_eq(fd.not_preserved(F3, [A("A C"), A("B C")]), [(A("A B"), A("C"))], "AB -> C is lost by AC, BC")
check_eq(fd.not_preserved(FW, DW), [], "the five tables keep every rule")
check_eq(fd.not_preserved(fd.parse("A -> B; B -> C"), [A("A B"), A("A C")]), [(A("B"), A("C"))], "B -> C lost")
check_eq(fd.not_preserved(fd.parse("A -> B; B -> C; A -> C"), [A("A B"), A("B C")]), [], "A -> C follows")

# 6.8
ok = True
for _ in range(80):
    R6 = A("A B C D E F")
    G = random_fds(R6, rng, rng.randint(2, 6))
    D = fd.synthesize(R6, G)
    ok &= frozenset().union(*D) == R6 and all(brute_3nf(P, G) for P in D)
    ok &= fd.lossless(R6, G, D) and not fd.not_preserved(G, D)
check(ok, "synthesis: every part in 3NF, lossless, every FD kept (80 random sets)")
check_eq(fd.synthesize(R3, F3), [A("A B C")], "R(A,B,C), AB -> C, C -> B is already in 3NF")
check_eq(fd.synthesize(RW, FW), DW, "the wide table: the same five tables as BCNF")

# 6.9
got, cols = labdb.query_file(conn, "spellings.sql")
p = labdb.df(conn, "SELECT brand_key, brand FROM release.products WHERE brand_key IS NOT NULL")
conn.rollback()
g = p.groupby("brand_key").agg(spellings=("brand", "nunique"), products=("brand", "size"))
g = g[g.spellings > 1].reset_index().sort_values(["products", "brand_key"], ascending=[False, True]).head(10)
check_eq(cols, ["brand_key", "spellings", "products", "as_written"], "the columns")
check_eq([r[:3] for r in got], [tuple(x) for x in g[["brand_key", "spellings", "products"]].itertuples(index=False)],
         "the ten brand keys")
check_eq(got[0][3], " | ".join(sorted(p[p.brand_key == got[0][0]].brand.unique())), "the spellings, in order")
report("test_fd")
