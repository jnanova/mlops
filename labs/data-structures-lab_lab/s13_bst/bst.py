"""bst.py: a binary search tree in Python (Session 13), as in bst.c. Python has no pointer to a link, so insertion and
deletion keep the parent of the current node and which side of it they came down. The in-order walk and the range
query are recursive, as in C: their depth is the height of the tree, and Python allows a depth of only about 1000."""


class BNode:
    __slots__ = ("key", "left", "right")

    def __init__(self, key):
        self.key, self.left, self.right = key, None, None


class Bst:
    """The fields of Bst in bst.h."""

    def __init__(self):
        self.root, self.n, self.compares, self.visits = None, 0, 0, 0


def bst_insert(t, key):
    """True if inserted, False if the key was already there."""
    # TODO 13.6: Walk down from the root keeping the parent; hang a new node on the side where the walk fell off
    raise NotImplementedError("TODO 13.6")


def bst_contains(t, key):
    # TODO 13.7: Walk down from the root, counting one comparison for each node, until the key or None
    raise NotImplementedError("TODO 13.7")


def _walk(p, out):
    # TODO 13.8: The left subtree, then the node, then the right subtree, appending to out
    raise NotImplementedError("TODO 13.8")


def bst_inorder(t):
    out = []
    _walk(t.root, out)
    return out


def _range_walk(t, p, lo, hi, out):
    # TODO 13.9: As the walk, but go left only if the key is above lo, and right only if it is below hi
    raise NotImplementedError("TODO 13.9")


def bst_range(t, lo, hi):
    out = []
    _range_walk(t, t.root, lo, hi, out)
    return out


def _replace(t, parent, old, new):
    """Puts new where old hangs from parent (or at the root): what *link = new does in bst.c."""
    if parent is None:
        t.root = new
    elif parent.left is old:
        parent.left = new
    else:
        parent.right = new


def bst_delete(t, key):
    """True if deleted, False if the key was not there."""
    parent, d = None, t.root
    while d is not None and d.key != key:
        t.compares += 1
        parent, d = d, (d.left if key < d.key else d.right)
    if d is None:
        return False
    t.compares += 1
    # TODO 13.10: No left child: its right child takes its place (and the mirror). Two children: unlink the successor and put it in d's place
    raise NotImplementedError("TODO 13.10")
    t.n -= 1
    return True


def bst_height(t):
    """Edges on the longest path from the root; -1 if empty. Level by level, so that any height is safe."""
    if t.root is None:
        return -1
    level, h = [t.root], -1
    while level:
        level = [c for p in level for c in (p.left, p.right) if c is not None]
        h += 1
    return h
