"""ra.py (Lab 1): relational algebra in Python, to see what SQL does underneath.

A relation is a set of tuples over a list of attributes. Here it is a Relation: attrs, a tuple of attribute names,
and rows, a frozenset of tuples of the same length. Because rows is a set, a relation never holds the same tuple
twice and its rows have no order: exactly the relational model of Lecture 2. Every operator takes relations and
returns a new relation, so operators compose into expressions (Lectures 3 and 4).

    Relation(attrs, rows)        a relation (given); r.dicts() gives its rows as dicts, sorted
    from_sql(conn, sql)          the result of a query as a Relation (duplicates removed) (given)
    select(r, pred)              sigma: the rows for which pred(row as a dict) is true
    project(r, attrs)            pi: only the attributes attrs, in that order; duplicates disappear
    rename(r, mapping)           rho: attributes renamed by mapping {old: new}
    product(r, s)                r x s: every row of r with every row of s (the attribute names must differ)
    natural_join(r, s)           r |x| s: the pairs that agree on all the attributes the two share
    union(r, s), difference(r, s)  r u s and r - s, for relations with the same attributes
    vegan_no_additive(conn)      the vegan products that list no additive, as an expression of the operators
"""
import os
import sys
from collections import namedtuple

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))


class Relation(namedtuple("Relation", "attrs rows")):
    """Given. A relation: attrs is a tuple of names, rows a frozenset of tuples."""

    def __new__(cls, attrs, rows):
        attrs = tuple(attrs)
        rows = frozenset(tuple(r) for r in rows)
        if len(set(attrs)) != len(attrs):
            raise ValueError("an attribute is named twice: %s" % (attrs,))
        if any(len(r) != len(attrs) for r in rows):
            raise ValueError("a row has the wrong number of values")
        return super().__new__(cls, attrs, rows)

    def __len__(self):
        return len(self.rows)

    def dicts(self):
        """The rows as dicts, sorted (None sorts first), for printing and testing."""
        key = lambda t: tuple((v is not None, v) for v in t)  # noqa: E731
        return [dict(zip(self.attrs, t)) for t in sorted(self.rows, key=key)]


def from_sql(conn, sql, params=None):
    """Given. Runs a query and returns its result as a Relation (a duplicate row is kept once)."""
    with conn.cursor() as cur:
        cur.execute(sql, params)
        return Relation([d.name for d in cur.description], cur.fetchall())


def select(r, pred):
    """sigma_pred(r): a Relation with the attributes of r and the rows t for which pred(dict(zip(r.attrs, t))) is
    true."""
    # TODO 1.1: Selection: keep the rows that satisfy a condition
    raise NotImplementedError("TODO 1.1")


def project(r, attrs):
    """pi_attrs(r): the attributes attrs (each must be one of r's), in the order given. A ValueError for an
    attribute that r does not have. Rows that become equal are one row."""
    # TODO 1.2: Projection: keep some attributes, and see duplicates disappear
    raise NotImplementedError("TODO 1.2")


def rename(r, mapping):
    """rho(r): the same rows, each attribute a renamed to mapping[a] if a is in mapping."""
    # TODO 1.3: Renaming
    raise NotImplementedError("TODO 1.3")


def product(r, s):
    """r x s: attributes r.attrs + s.attrs (a ValueError if they share a name: rename first) and a row for every
    pair of a row of r and a row of s."""
    # TODO 1.4: Cartesian product
    raise NotImplementedError("TODO 1.4")


def natural_join(r, s):
    """r |x| s: the attributes of r, then those of s that r does not have; a row for every pair of rows that agree
    on all the shared attributes. With no shared attribute it is the product. Build a dict from the shared values
    to the rows of s, so that each row of r finds its partners at once (a hash join, Lecture 25)."""
    # TODO 1.5: Natural join, with a dict of the rows of s by the shared values
    raise NotImplementedError("TODO 1.5")


def union(r, s):
    """r u s. A ValueError unless r and s have the same attributes in the same order."""
    # TODO 1.6: Union and difference need relations with the same attributes
    raise NotImplementedError("TODO 1.6")


def difference(r, s):
    """r - s: the rows of r that are not rows of s. A ValueError unless the attributes are the same."""
    if r.attrs != s.attrs:
        raise ValueError("not union-compatible: %s and %s" % (r.attrs, s.attrs))
    return Relation(r.attrs, r.rows - s.rows)


def vegan_no_additive(conn):
    """The products labelled vegan that list no additive, with their names:
        pi_{code, product_name}( (pi_code(sigma_{label = 'vegan'}(Labels)) - pi_code(Additives)) |x| Products )
    Labels, Additives and Products are the release tables release.labels, release.additives and the attributes
    code and product_name of release.products, read with from_sql (no WHERE in the SQL: the selection is yours)."""
    # TODO 1.7: A query as an expression of the operators
    raise NotImplementedError("TODO 1.7")
