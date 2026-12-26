"""dsu.py: disjoint sets of the elements 0 .. n-1 (union-find) as a forest in a list, with union by rank and path
compression, each of which can be switched off, and the regions of an image (Session 16), as dsu.c."""


class DSU:
    def __init__(self, n, by_rank=True, compress=True):
        self.parent = list(range(n))    # parent[x] == x: x is the root of its tree, which names its set
        self.rank = [0] * n             # an upper bound on the height of the tree of a root
        self.n, self.sets = n, n
        self.steps = 0                  # the links followed by dsu_find (the first pass only)
        self.by_rank, self.compress = by_rank, compress


def dsu_find(d, x):
    """The root of the tree of x; with compress, every node of the path is then made a child of the root."""
    # TODO 16.5: Walk up to the root, counting each link followed in d.steps; then, if d.compress, make each node of the path point to the root
    raise NotImplementedError("TODO 16.5")


def dsu_union(d, x, y):
    """Joins the sets of x and y: True if they were two sets, False if one (the rules of dsu_union in dsu.h)."""
    rx, ry = dsu_find(d, x), dsu_find(d, y)
    # TODO 16.6: If the roots are equal, return False. With union by rank, make rx the root of larger rank; put ry under rx, raise rx's rank on equal ranks; one set fewer
    raise NotImplementedError("TODO 16.6")


def dsu_height(d):
    """The height of the tallest tree (0 for singletons), in O(n)."""
    depth = [0 if d.parent[x] == x else -1 for x in range(d.n)]
    for x in range(d.n):
        y, k = x, 0
        while depth[y] < 0:              # walk up to the first node of known depth ...
            y, k = d.parent[y], k + 1
        top, y = depth[y] + k, x
        while depth[y] < 0:              # ... then fill in the depths on the way, from x down
            depth[y], top, y = top, top - 1, d.parent[y]
    return max(depth, default=0)


def label_regions(d, rows):
    """The regions of '#' pixels of the image rows (a list of equal strings), joined through their four neighbours.
    Returns (k, label): k regions, and label[r * w + c] the number of the region of pixel (r, c), counting regions in
    the order of their first pixel row by row, or -1 for a '.' pixel. d must be a DSU of h * w elements."""
    h, w = len(rows), len(rows[0]) if rows else 0
    # TODO 16.7: For every '#' pixel, join it with its right and its lower neighbour when they are '#' too
    raise NotImplementedError("TODO 16.7")
    label, num = [-1] * (h * w), {}
    # TODO 16.8: Row by row, give each '#' pixel the number of its root's region, starting a new number for a new root
    raise NotImplementedError("TODO 16.8")
    return len(num), label
