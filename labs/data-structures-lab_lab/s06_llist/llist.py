"""llist.py: a singly linked list and a doubly linked list with a sentinel, in Python (Session 6), written as llist.c
is. A node is a small record; Python frees it by itself when no reference to it is left."""


class Node:
    """A node of a singly linked list: a record with two fields."""

    def __init__(self, val, next=None):
        self.val = val
        self.next = next


class SList:
    def __init__(self):
        self.head = None
        self.n = 0


def sl_push(l, x):
    l.head = Node(x, l.head)
    l.n += 1


def sl_pop(l):
    """Removes and returns the first element; IndexError if the list is empty."""
    if l.head is None:
        raise IndexError("pop from an empty list")
    x = l.head.val
    l.head = l.head.next
    l.n -= 1
    return x


def sl_find(l, x):
    p = l.head
    while p is not None and p.val != x:
        p = p.next
    return p


def sl_delete(l, x):
    """Deletes the first node holding x; True if one was deleted."""
    # TODO 6.7: Walk with prev and p; unlink p by changing the head or prev.next
    return False


def sl_reverse(l):
    # TODO 6.8: Take the nodes off the front one by one and push them onto a reversed list
    pass


def sl_values(l):
    out, p = [], l.head
    while p is not None:
        out.append(p.val)
        p = p.next
    return out


class DNode:
    def __init__(self, val):
        self.val = val
        self.prev = self.next = None


class DList:
    def __init__(self):
        self.sent = DNode(None)             # the sentinel: sent.next is the first node, sent.prev the last
        self.sent.next = self.sent.prev = self.sent
        self.n = 0


def dl_insert_after(l, p, x):
    """A new node holding x after the node p (which may be l.sent); returns it."""
    # TODO 6.9: Make the node q, set its two links, then make its neighbours point at it
    return None


def dl_remove(l, p):
    # TODO 6.10: Make the two neighbours of p point at each other
    pass


def dl_values(l, backwards=False):
    out, p = [], (l.sent.prev if backwards else l.sent.next)
    while p is not l.sent:
        out.append(p.val)
        p = p.prev if backwards else p.next
    return out
