"""avl.py: an AVL tree in Python (Session 13, extension), as in avl.c."""


class ANode:
    __slots__ = ("key", "height", "left", "right")

    def __init__(self, key):
        self.key, self.height, self.left, self.right = key, 0, None, None


class Avl:
    """The fields of Avl in avl.h."""

    def __init__(self):
        self.root, self.n, self.rotations = None, 0, 0


def ht(p):
    return -1 if p is None else p.height


def fix_height(p):
    p.height = 1 + max(ht(p.left), ht(p.right))


def rotate_right(y):
    # TODO 13.14: x = y's left child moves up; x's right subtree becomes y's left; fix the heights, y's first
    raise NotImplementedError("TODO 13.14")


def rotate_left(x):
    # TODO 13.15: The mirror image of rotate_right
    raise NotImplementedError("TODO 13.15")


def rebalance(t, p):
    fix_height(p)
    bal = ht(p.left) - ht(p.right)            # the balance factor of Lecture 19: left minus right
    # TODO 13.16: Balance +2 (left heavy): if the left child leans right, rotate it left first (LR); then rotate p right. Balance -2: the mirror
    raise NotImplementedError("TODO 13.16")
    return p


def _insert(t, p, key):
    """Returns (the new root of p's subtree, True if inserted)."""
    if p is None:
        return ANode(key), True
    if key == p.key:
        return p, False
    if key < p.key:
        p.left, done = _insert(t, p.left, key)
    else:
        p.right, done = _insert(t, p.right, key)
    return rebalance(t, p), done


def avl_insert(t, key):
    t.root, done = _insert(t, t.root, key)
    t.n += done
    return done


def avl_contains(t, key):
    p = t.root
    while p is not None:
        if key == p.key:
            return True
        p = p.left if key < p.key else p.right
    return False


def avl_height(t):
    return ht(t.root)


def avl_check(t):
    def ok(p, lo, hi):
        if p is None:
            return True
        if (lo is not None and p.key <= lo) or (hi is not None and p.key >= hi):
            return False
        if p.height != 1 + max(ht(p.left), ht(p.right)) or abs(ht(p.right) - ht(p.left)) > 1:
            return False
        return ok(p.left, lo, p.key) and ok(p.right, p.key, hi)
    return ok(t.root, None, None)
