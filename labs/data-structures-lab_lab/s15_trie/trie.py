"""trie.py: a trie of words with counts, prefix queries and autocomplete (Session 15), as trie.c. A node keeps its
children in a dict from a letter to the child, so it holds only the links it uses; the walk of a subtree takes the
letters in sorted order, so that the words come out in alphabetical order, as in C. autocomplete uses top_k of
Session 14 (../s14_heap/heap.py)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "s14_heap"))
from heap import Counter, top_k  # noqa: E402

MAXW = 32                                  # words have 1 to 31 letters, as in trie.h


class TNode:
    __slots__ = ("next", "count")

    def __init__(self):
        self.next = {}                     # a letter -> the child for it
        self.count = 0                     # > 0 if a word ends here


class Trie:
    def __init__(self):
        self.root = TNode()
        self.nodes, self.words, self.visits = 1, 0, 0


def _valid(w):
    return 0 < len(w) < MAXW and all("a" <= ch <= "z" for ch in w)


def trie_add(t, w, count=1):
    """Adds count (> 0) to the count of w: 1 if w is new, 0 if it was there, -1 if w is not a valid word."""
    if not _valid(w) or count <= 0:
        return -1
    p = t.root
    # TODO 15.6: Walk down along the letters of w, making each missing child; then add count to the last node's count
    raise NotImplementedError("TODO 15.6")


def _find(p, s):
    """The node of the string s below p, or None."""
    # TODO 15.7: Follow the child of each letter of s; return None as soon as one is missing
    raise NotImplementedError("TODO 15.7")


def trie_count(t, w):
    if not _valid(w):
        return 0
    p = _find(t.root, w)
    return p.count if p else 0


def _collect(t, p, buf, found, limit):
    """Appends (word, count) for the words of the subtree p to found, in alphabetical order; buf holds the letters of
    the path to p. Stops when found has limit words (limit None: no limit)."""
    # TODO 15.8: Stop if found is full; count the visit; if a word ends at p, append it; then walk the children in sorted order, keeping buf as the path
    raise NotImplementedError("TODO 15.8")


def trie_prefix(t, prefix, limit=None):
    """The words that begin with prefix, as pairs (word, count) in alphabetical order, at most limit of them."""
    if len(prefix) >= MAXW or (prefix and not _valid(prefix)):
        return []
    found = []
    # TODO 15.9: Find the node of the prefix; if there is one, collect its subtree with the prefix as the path
    raise NotImplementedError("TODO 15.9")
    return found


def autocomplete(t, prefix, k):
    """The k most frequent words that begin with prefix, as pairs (word, count), most frequent first; of equal counts
    the alphabetically first comes first."""
    # TODO 15.10: Collect the words of the prefix; make item i = (count, -i); keep the k largest with top_k of Session 14 and turn them back into words
    raise NotImplementedError("TODO 15.10")
