"""Sparse matrices: compressed sparse rows, fill-in and orderings (Lectures 15 and 16). In practice: scipy.sparse."""
import numpy as np


class CSR:
    """A sparse matrix stored by rows: the values, their columns, and where each row starts."""

    def __init__(self, shape, rows, cols, vals):
        """Build from triples (row, column, value); triples with the same place are added."""
        table = {}
        for i, j, v in zip(rows, cols, vals):
            table[int(i), int(j)] = table.get((int(i), int(j)), 0.0) + float(v)
        self.shape = shape
        self.data, self.indices, self.indptr = [], [], [0]
        items = sorted(table)
        k = 0
        for i in range(shape[0]):
            while k < len(items) and items[k][0] == i:
                self.data.append(table[items[k]])
                self.indices.append(items[k][1])
                k += 1
            self.indptr.append(k)

    def matvec(self, x):
        """y = A x in 2 nnz flops: each row meets only its own nonzeros."""
        y = np.zeros(self.shape[0])
        for i in range(self.shape[0]):
            for k in range(self.indptr[i], self.indptr[i + 1]):
                y[i] += self.data[k] * x[self.indices[k]]
        return y


def graph_of(A):
    """The graph of a symmetric matrix: node i is joined to node j when A[i, j] is not zero."""
    A = A.toarray() if hasattr(A, "toarray") else np.asarray(A)
    return {i: {int(j) for j in np.nonzero(A[i])[0] if j != i} for i in range(len(A))}


def eliminate(graph, order):
    """Eliminate the nodes in the given order. Removing a node joins all its remaining neighbours to each other.

    Returns the list of new edges (the fill-in) and the number of nonzeros of L (the diagonal included)."""
    g = {i: set(s) for i, s in graph.items()}
    fill, nnz = [], 0
    for v in order:
        nb = sorted(g.pop(v))
        nnz += 1 + len(nb)
        for a in nb:
            g[a].discard(v)
        for x, a in enumerate(nb):
            for b in nb[x + 1:]:
                if b not in g[a]:
                    g[a].add(b)
                    g[b].add(a)
                    fill.append((a, b))
    return fill, nnz


def minimum_degree(graph):
    """An elimination order: always take a node with the fewest neighbours left (the lowest number in a tie)."""
    g = {i: set(s) for i, s in graph.items()}
    order = []
    while g:
        v = min(g, key=lambda i: (len(g[i]), i))
        nb = g.pop(v)
        order.append(v)
        for a in nb:
            g[a] |= nb
            g[a] -= {a, v}
    return order


def nested_dissection(m):
    """Nested dissection of an m x m grid (nodes numbered row by row): halve, number the dividing line last."""
    def go(r0, r1, c0, c1):
        if r0 >= r1 or c0 >= c1:
            return []
        if (r1 - r0) * (c1 - c0) <= 4:
            return [r * m + c for r in range(r0, r1) for c in range(c0, c1)]
        if c1 - c0 >= r1 - r0:
            k = (c0 + c1) // 2
            return go(r0, r1, c0, k) + go(r0, r1, k + 1, c1) + [r * m + k for r in range(r0, r1)]
        k = (r0 + r1) // 2
        return go(r0, k, c0, c1) + go(k + 1, r1, c0, c1) + [k * m + c for c in range(c0, c1)]
    return go(0, m, 0, m)
