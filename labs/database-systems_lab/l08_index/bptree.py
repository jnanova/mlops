"""bptree.py (Lab 8): a B+ tree in memory.

Every node holds at most `order` keys, in order. An inner node with keys k1 < ... < km has m + 1 children: child i
holds the keys k with k_i <= k < k_(i+1). A leaf holds keys and, for each key, the list of its values (row ids);
the leaves are chained by `next`, from left to right. All leaves are at the same depth.

    t = BPlusTree(order=4)
    t.insert(key, value)       add a value under a key (a key met again gets one more value, as a posting list)
    t.search(key)              the list of values of key, or []
    t.range(lo, hi)            every (key, value) with lo <= key <= hi, in key order
    BPlusTree.bulk_load(pairs, order, fill)   build the tree from sorted pairs, leaf by leaf, as CREATE INDEX does
    t.stats()                  height, nodes, leaves, keys, and how full the leaves are (given)
"""
from bisect import bisect_left, bisect_right


class Node:
    def __init__(self, leaf):
        self.leaf = leaf
        self.keys = []
        self.kids = []          # an inner node: its children; a leaf: one list of values for each key
        self.next = None        # a leaf: the leaf to its right


class BPlusTree:
    def __init__(self, order=4):
        assert order >= 3
        self.order = order
        self.root = Node(True)

    def find_leaf(self, key):
        """The leaf where key is or would be: from the root, follow child bisect_right(keys, key) down to a leaf."""
        # TODO 8.1: Search: down from the root to a leaf
        raise NotImplementedError("TODO 8.1")

    def search(self, key):
        """Given."""
        leaf = self.find_leaf(key)
        i = bisect_left(leaf.keys, key)
        return list(leaf.kids[i]) if i < len(leaf.keys) and leaf.keys[i] == key else []

    def split(self, node):
        """node has order + 1 keys: split it in two at mid = len(keys) // 2 and return (separator, right node).
        A leaf keeps keys[:mid] and gives keys[mid:] (with their value lists) to the new right leaf; the separator
        is a COPY of the right leaf's first key; the right leaf goes into the chain after node. An inner node keeps
        keys[:mid] and children[:mid + 1], gives keys[mid + 1:] and children[mid + 1:] to the right node, and
        PUSHES keys[mid] up as the separator (it stays in neither half)."""
        # TODO 8.2: Splitting a full node: copy up from a leaf, push up from an inner node
        raise NotImplementedError("TODO 8.2")

    def _insert(self, node, key, value):
        """Insert into the subtree of node; return None, or (separator, right node) if node split. In a leaf: add
        the value to the key's list, or insert the key with [value] at bisect_left. In an inner node: insert into
        child i = bisect_right(keys, key); if that child split, insert the separator at i and the right node at
        i + 1. Either way, if node now has more than order keys, return self.split(node)."""
        # TODO 8.3: Insert: down to a leaf, splits on the way back up
        raise NotImplementedError("TODO 8.3")

    def insert(self, key, value):
        """Given: when the root splits, a new root with one key; the tree grows at the top."""
        up = self._insert(self.root, key, value)
        if up is not None:
            root = Node(False)
            root.keys, root.kids = [up[0]], [self.root, up[1]]
            self.root = root

    def range(self, lo, hi):
        """Every (key, value) with lo <= key <= hi, in order of key and then of insertion: find the leaf of lo, then
        walk along the leaves by next until a key is above hi."""
        # TODO 8.4: A range scan along the leaves
        raise NotImplementedError("TODO 8.4")

    @classmethod
    def bulk_load(cls, pairs, order=4, fill=0.9):
        """Build a tree from (key, value) pairs sorted by key, bottom up. Leaves: group the pairs by key (a key's
        values in one list) and put n = max(2, int(order * fill)) keys in each leaf, chained by next. Then, level
        by level, put n + 1 nodes under each parent, except that a last parent never gets a lone child (it takes
        one from the parent on its left); a parent's keys are the smallest keys under each of its children except
        the first. Stop when one node is left: the root."""
        # TODO 8.5: Bulk loading: sorted data, built from the leaves up
        raise NotImplementedError("TODO 8.5")

    def stats(self):
        """Given: height (levels, a lone leaf is 1), nodes, leaves, keys, and the average fill of the leaves."""
        h, node = 1, self.root
        while not node.leaf:
            node, h = node.kids[0], h + 1
        nodes, level = 0, [self.root]
        while level:
            nodes += len(level)
            level = [c for nd in level if not nd.leaf for c in nd.kids]
        leaves, keys, leaf = 0, 0, node
        while leaf is not None:
            leaves, keys, leaf = leaves + 1, keys + len(leaf.keys), leaf.next
        return {"height": h, "nodes": nodes, "leaves": leaves, "keys": keys,
                "fill": keys / (leaves * self.order) if leaves else 0.0}
