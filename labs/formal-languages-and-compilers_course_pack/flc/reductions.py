"""NP-complete problems and the polynomial-time reductions of Unit 4, with verifiers, exact solvers for small
instances (to test the reductions) and the algorithms of Lecture 36 for coping with hardness.

A graph is a pair (vertices, edges): a list of vertex names and a set of frozensets {u, v}.
"""
import itertools

from . import sat


def graph(vertices, edges):
    return list(vertices), {frozenset(e) for e in edges}


def adjacent(G, u, v):
    return frozenset((u, v)) in G[1]


def complement(G):
    V, E = G
    return list(V), {frozenset((u, v)) for u, v in itertools.combinations(V, 2) if frozenset((u, v)) not in E}


# ---------------------------------------------------------------------- verifiers (certificates checked fast)
def is_clique(G, S):
    return all(adjacent(G, u, v) for u, v in itertools.combinations(S, 2))


def is_independent(G, S):
    return not any(adjacent(G, u, v) for u, v in itertools.combinations(S, 2))


def is_vertex_cover(G, S):
    S = set(S)
    return all(e & S for e in G[1])


def is_colouring(G, col):
    return all(col[u] != col[v] for u, v in map(tuple, G[1]))


def is_hampath(G, path):
    V = G[0]
    return (sorted(path, key=str) == sorted(V, key=str) and len(set(path)) == len(V)
            and all(adjacent(G, a, b) for a, b in zip(path, path[1:])))


# ---------------------------------------------------------------------- exact solvers (exponential; small inputs)
def max_clique(G):
    V = G[0]
    for k in range(len(V), 0, -1):
        for S in itertools.combinations(V, k):
            if is_clique(G, S):
                return list(S)
    return []


def has_clique(G, k):
    """Is there a clique of k vertices? Backtracking that only extends a clique by vertices adjacent to all of it
    (exponential in the worst case, fast on the small graphs of the lectures)."""
    V = G[0]
    nb = {v: {u for u in V if frozenset((u, v)) in G[1]} for v in V}

    def grow(size, cand):
        if size == k:
            return True
        if size + len(cand) < k:
            return False
        for i, v in enumerate(cand):
            if grow(size + 1, [u for u in cand[i + 1:] if u in nb[v]]):
                return True
        return False
    return grow(0, list(V))


def min_vertex_cover(G):
    V = G[0]
    for k in range(len(V) + 1):
        for S in itertools.combinations(V, k):
            if is_vertex_cover(G, S):
                return list(S)


def three_colouring(G):
    """A 3-colouring by backtracking (vertices in the given order), or None."""
    V, E = G
    nb = {v: [u for u in V if frozenset((u, v)) in E] for v in V}
    col = {}

    def go():
        left = [v for v in V if v not in col]
        if not left:
            return True
        # the uncoloured vertex with the fewest colours left (ties: the first in order)
        v = min(left, key=lambda v: len({col[u] for u in nb[v] if u in col}) * -1)
        for c in (0, 1, 2):
            if all(col.get(u) != c for u in nb[v]):
                col[v] = c
                if go():
                    return True
                del col[v]
        return False
    return dict(col) if go() else None


def hampath(G):
    """A Hamiltonian path by dynamic programming over subsets (Held-Karp, O(2^n n^2)), or None."""
    V = G[0]
    n = len(V)
    idx = {v: i for i, v in enumerate(V)}
    nb = [[idx[u] for u in V if adjacent(G, u, v)] for v in V]
    best = {}
    for i in range(n):
        best[(1 << i, i)] = None
    for mask in range(1, 1 << n):
        for j in range(n):
            if (mask, j) not in best:
                continue
            for k in nb[j]:
                if not mask & (1 << k) and (mask | 1 << k, k) not in best:
                    best[(mask | 1 << k, k)] = j
    full = (1 << n) - 1
    for j in range(n):
        if (full, j) in best:
            path, mask = [j], full
            while best[(mask, path[-1])] is not None:
                p = best[(mask, path[-1])]
                mask &= ~(1 << path[-1])
                path.append(p)
            return [V[i] for i in reversed(path)]
    return None


def subset_sum_brute(nums, t):
    """Try all subsets. Returns (indices of a subset or None, number of subsets tried)."""
    tried = 0
    for k in range(len(nums) + 1):
        for S in itertools.combinations(range(len(nums)), k):
            tried += 1
            if sum(nums[i] for i in S) == t:
                return list(S), tried
    return None, tried


def subset_sum_dp(nums, t):
    """The pseudo-polynomial dynamic program: reachable sums up to t, O(n t) work. Returns (subset or None,
    number of table cells)."""
    reach = {0: []}
    cells = 0
    for i, a in enumerate(nums):
        new = dict(reach)
        for s, S in reach.items():
            cells += 1
            if s + a <= t and s + a not in new:
                new[s + a] = S + [i]
        reach = new
    return reach.get(t), cells


# ---------------------------------------------------------------------- reductions
def three_sat_to_clique(cnf):
    """3SAT <=p CLIQUE (Lecture 32): a vertex for each literal of each clause; edges join literals of different
    clauses that do not contradict each other; k = the number of clauses."""
    V = [(i, j) for i, c in enumerate(cnf) for j in range(len(c))]
    lit = {(i, j): cnf[i][j] for i, j in V}
    E = {frozenset((u, v)) for u, v in itertools.combinations(V, 2) if u[0] != v[0] and lit[u] != -lit[v]}
    return (V, E), len(cnf), lit


def clique_to_independent_set(G, k):
    """CLIQUE <=p INDEPENDENT-SET: the complement graph, the same k."""
    return complement(G), k


def independent_set_to_vertex_cover(G, k):
    """INDEPENDENT-SET <=p VERTEX-COVER: the same graph, n - k."""
    return G, len(G[0]) - k


def three_sat_to_subset_sum(cnf):
    """3SAT <=p SUBSET-SUM (Lecture 33): decimal numbers with one column for each variable and one for each clause.
    y_i (x_i true) and z_i (x_i false) have a 1 in column i and a 1 in the columns of the clauses their literal
    satisfies; g_j and h_j are two slack numbers with a 1 in clause column j. The target has 1 in each variable
    column and 3 in each clause column. No column can carry (at most 5 ones a column). Returns (numbers, target,
    names)."""
    vs = sat.variables(cnf)
    n, m = len(vs), len(cnf)
    width = n + m

    def num(cols):
        return int("".join(str(cols.get(k, 0)) for k in range(width)))
    nums, names = [], []
    for i, x in enumerate(vs):
        for sign, nm in ((1, f"y{x}"), (-1, f"z{x}")):
            cols = {i: 1}
            for j, c in enumerate(cnf):
                if sign * x in c:
                    cols[n + j] = 1
            nums.append(num(cols))
            names.append(nm)
    for j in range(m):
        for nm in (f"g{j + 1}", f"h{j + 1}"):
            nums.append(num({n + j: 1}))
            names.append(nm)
    target = int("1" * n + "3" * m)
    return nums, target, names


def three_sat_to_three_colouring(cnf):
    """3SAT <=p 3-COLOURING (Lecture 33): a palette triangle T, F, X; for each variable x, vertices x and ~x joined
    to each other and to X (so one is coloured as T, the other as F); for each clause (a ∨ b ∨ c), two OR gadgets,
    o1 = a OR b and o2 = o1 OR c, and o2 joined to F and X (so o2 must take the colour of T). An OR gadget with
    inputs a, b and output o has new vertices u, v and the edges a-u, b-v, u-v, u-o, v-o: if a and b take the colour
    of F, o must too."""
    V, E = ["T", "F", "X"], {frozenset(e) for e in (("T", "F"), ("F", "X"), ("T", "X"))}
    for x in sat.variables(cnf):
        V += [f"x{x}", f"~x{x}"]
        E |= {frozenset((f"x{x}", f"~x{x}")), frozenset((f"x{x}", "X")), frozenset((f"~x{x}", "X"))}

    def litv(l):
        return f"x{l}" if l > 0 else f"~x{-l}"
    for j, c in enumerate(cnf, 1):
        a, b, cc = (c * 3)[:3] if len(c) < 3 else c
        prev = litv(a)
        for g, inp in ((1, litv(b)), (2, litv(cc))):
            u, v, o = f"c{j}u{g}", f"c{j}v{g}", f"c{j}o{g}"
            V += [u, v, o]
            E |= {frozenset(e) for e in ((prev, u), (inp, v), (u, v), (u, o), (v, o))}
            prev = o
        E |= {frozenset((prev, "F")), frozenset((prev, "X"))}
    return V, E


# ---------------------------------------------------------------------- coping with hardness (Lecture 36)
def vertex_cover_2approx(G):
    """Take both ends of every edge of a maximal matching: a cover at most twice the minimum."""
    cover = set()
    for e in sorted(G[1], key=lambda e: sorted(map(str, e))):
        if not e & cover:
            cover |= e
    return sorted(cover, key=str)


def vertex_cover_fpt(G, k, stats=None):
    """Is there a vertex cover of at most k vertices? A bounded search tree: pick an uncovered edge {u, v}; one of
    u, v is in the cover; recurse with k - 1. At most 2^k leaves, so O(2^k |E|) time: fast when k is small."""
    if stats is not None:
        stats["calls"] = stats.get("calls", 0) + 1
    E = G[1]
    if not E:
        return []
    if k == 0:
        return None
    e = min(E, key=lambda e: sorted(map(str, e)))
    for u in sorted(e, key=str):
        rest = {f for f in E if u not in f}
        r = vertex_cover_fpt((G[0], rest), k - 1, stats)
        if r is not None:
            return [u] + r
    return None
