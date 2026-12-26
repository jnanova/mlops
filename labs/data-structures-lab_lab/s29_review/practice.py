"""practice.py: the practice practical test of Session 29 in Python, as practice.c: merging k sorted runs with a heap,
and two colours for a graph by breadth-first search. The heap is heapq; the graphs are made by wgraph_of of given.py."""
import heapq
from collections import deque


# ---- 29A: merging k sorted runs with a heap -----------------------------------------------------------------------
def merge_k(runs):
    """The values of runs, a list of lists each sorted in increasing order, merged into one sorted list, with a heap
    of at most len(runs) pairs (value, i), one for the next value of each run not yet used up. Equal values come
    out in the order of their runs."""
    h = [(run[0], i) for i, run in enumerate(runs) if run]
    heapq.heapify(h)
    pos = [0] * len(runs)                           # pos[i]: the place in run i of its value in the heap
    out = []
    # TODO 29.5: While h is not empty: pop (x, i), append x to out, move pos[i] on, and push the next value of run i if it has one
    raise NotImplementedError("TODO 29.5")
    return out


# ---- 29B: two colours for a graph ---------------------------------------------------------------------------------
def two_colour(g):
    """Colours the vertices of the undirected graph g with 0 and 1 so that every edge joins two different colours, by
    breadth-first search from each vertex not yet coloured, in the order of g, which gets colour 0. Returns a
    dictionary vertex -> colour, or None if an edge joins two vertices of the same colour."""
    colour = {}
    # TODO 29.6: For each vertex v of g not in colour: colour it 0 and search from it with a deque, giving each neighbour not yet coloured the other colour; return None at an edge inside one colour
    raise NotImplementedError("TODO 29.6")
    return colour
