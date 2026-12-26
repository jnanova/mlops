"""fd.py (Lab 6): functional dependencies, and the design of tables from them.

An attribute is a string; a set of attributes is a frozenset; a functional dependency (FD) X -> Y is a pair
(X, Y) of frozensets; a set of FDs is a list of such pairs. parse("code -> brand, nova_group; brand -> brand_key")
makes a list of FDs from text, and show(fds) prints one.

    holds(df, lhs, rhs)        does the FD lhs -> rhs hold in the rows of a DataFrame?
    closure(X, fds)            the attributes that X determines
    keys(R, fds)               every candidate key of a table with the attributes R
    minimal_cover(fds)         a minimal set of FDs equivalent to fds
    project(fds, S)            the FDs that hold on a part S of the attributes (given)
    bcnf(R, fds)               a lossless decomposition of R into tables in Boyce-Codd normal form
    lossless(R, fds, parts)    does joining the parts give back exactly the original table? (the chase)
    not_preserved(fds, parts)  the FDs that can no longer be checked inside single tables
    synthesize(R, fds)         a decomposition into third normal form that keeps every FD
"""
import itertools
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))


def attrs(text):
    """Given: 'a, b c' -> frozenset({'a', 'b', 'c'})."""
    return frozenset(text.replace(",", " ").split())


def parse(text):
    """Given: 'A -> B, C; C D -> E' -> [({A}, {B, C}), ({C, D}, {E})]."""
    out = []
    for part in text.replace("\n", ";").split(";"):
        if part.strip():
            lhs, rhs = part.split("->")
            out.append((attrs(lhs), attrs(rhs)))
    return out


def fmt(fd):
    """Given: one FD as text, its attributes in alphabetical order."""
    return "%s -> %s" % (" ".join(sorted(fd[0])), " ".join(sorted(fd[1])))


def order(fds):
    """Given: a list of FDs in a fixed order (by left side, then right side), without repeats."""
    return sorted(set(fds), key=lambda f: (len(f[0]), sorted(f[0]), sorted(f[1])))


def show(fds):
    for f in order(fds):
        print("   ", fmt(f))


def holds(df, lhs, rhs):
    """True if every two rows of df that agree on all the columns lhs also agree on all the columns rhs. Rows with
    a NULL (NaN or None) in a column of lhs are left out, as a UNIQUE constraint leaves them out; a NULL in a column
    of rhs counts as a value (dropna=False), so NULL and 'x' disagree."""
    # TODO 6.1: Does an FD hold in the data?
    raise NotImplementedError("TODO 6.1")


def closure(X, fds):
    """X+, the closure of the attributes X under fds: start from X, and while some FD L -> R has L inside the set and
    R not yet inside it, add R. Return a frozenset."""
    # TODO 6.2: The closure of a set of attributes
    raise NotImplementedError("TODO 6.2")


def keys(R, fds):
    """Every candidate key of a table with the attributes R (a minimal set whose closure is all of R), as a list of
    frozensets sorted by sorted(key). An attribute that is on no right side is in every key; one that is on right
    sides only is in none; try the others in subsets of growing size, and skip any superset of a key found."""
    # TODO 6.3: All the candidate keys
    raise NotImplementedError("TODO 6.3")


def minimal_cover(fds):
    """A minimal cover of fds, in the order of order(): (1) one attribute on each right side, trivial FDs dropped;
    (2) from each left side, drop every attribute without which the FD still follows; (3) drop every FD that
    follows from the others. Use closure for both tests."""
    # TODO 6.4: The minimal cover
    raise NotImplementedError("TODO 6.4")


def project(fds, S):
    """Given: a minimal cover of the FDs that hold among the attributes S (the closure of each subset of S, cut to S).
    For each attribute, only the smallest left sides that determine it are kept, so the cover stays small."""
    S = frozenset(S)
    out = {}
    for k in range(1, len(S)):
        for X in itertools.combinations(sorted(S), k):
            X = frozenset(X)
            for a in (closure(X, fds) & S) - X:
                if not any(L <= X for L in out.get(a, [])):
                    out.setdefault(a, []).append(X)
    return minimal_cover([(X, frozenset([a])) for a, Ls in out.items() for X in Ls])


def is_bcnf(S, fds):
    """Given: True if the table S is in BCNF: the left side of every FD that holds on S is a superkey of S."""
    return all(closure(X, fds) >= frozenset(S) for X, _ in project(fds, S))


def bcnf(R, fds):
    """Decompose R into tables in BCNF, as a list of frozensets sorted by sorted(part). Keep a list of tables to do,
    starting with R. Take one; find the first FD X -> A of project(fds, S) whose X is not a superkey of S; if there
    is none, S is done; if there is, replace S by X+ (cut to S) and S minus (X+ - X)."""
    # TODO 6.5: Decomposition into BCNF
    raise NotImplementedError("TODO 6.5")


def lossless(R, fds, parts):
    """The chase. Make one row for each part: in each column of R, the symbol ('a', column) if the part has the
    column, else ('b', row number, column). While some FD X -> Y has two rows that agree on X but not on a column
    of Y, make them agree: replace the larger of the two symbols by the smaller one everywhere in that column.
    The decomposition is lossless if some row ends with an 'a' symbol in every column."""
    # TODO 6.6: Lossless join: the chase
    raise NotImplementedError("TODO 6.6")


def not_preserved(fds, parts):
    """The FDs of fds (in their order) that do not follow from the FDs that hold inside the single parts. For X -> Y:
    start with Z = X; for each part P, add (closure(Z & P) & P) to Z; repeat until Z stops growing; the FD is
    preserved if Y is inside Z. (No projection is needed.)"""
    # TODO 6.7: Dependency preservation
    raise NotImplementedError("TODO 6.7")


def synthesize(R, fds):
    """3NF synthesis: a minimal cover; one table X + (all the A with X -> A) for each left side X; if no table holds
    a key of R, add the first key (in the order of keys); drop any table contained in another. Return the tables as
    a list of frozensets sorted by sorted(part)."""
    # TODO 6.8: Synthesis into 3NF
    raise NotImplementedError("TODO 6.8")


WIDE_SQL = """SELECT a.code, p.product_name, p.brand, p.brand_key, p.food_group, p.food_subgroup, p.nova_group,
       a.tag, a.e_number, a.name, a.additive_class
FROM release.additives a JOIN release.products p USING (code)"""

RULES = """code -> product_name, brand, food_group, food_subgroup, nova_group
brand -> brand_key
food_subgroup -> food_group
tag -> e_number, name, additive_class"""


def wide(conn):
    """Given: the wide table W: one row per product and additive, with the product's and the additive's columns."""
    import labdb
    return labdb.df(conn, WIDE_SQL)


def find_fds(df):
    """Given: every FD with one attribute on each side that holds in df."""
    return [(frozenset([a]), frozenset([b])) for a in df.columns for b in df.columns
            if a != b and holds(df, [a], [b])]
