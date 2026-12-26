"""Model checking by exhaustive search (Lecture 36): explore every state a small model
can reach, and check a property in each.

    python3 tools/modelcheck.py

Part 1 checks the life of a review request (snackcheck.review): can the reviewer and the
system always bring a request to an end, without waiting for the canteen manager? Part 2
checks two reviewers who take requests from a shared list at the same time: can both
believe that they own the same request?
"""

from __future__ import annotations

from collections import deque

from snackcheck.review import FINAL, TRANSITIONS, State

ACTOR = {
    "assign": "reviewer",
    "ask": "reviewer",
    "uphold": "reviewer",
    "change": "reviewer",
    "withdraw": "manager",
    "answer": "manager",
    "expire": "system",
    "close": "system",
}


def reachable(table, start=State.OPEN, actors=None):
    """Every state reachable from start, with one shortest path (list of events) to
    each."""
    paths = {start: []}
    todo = deque([start])
    while todo:
        s = todo.popleft()
        for (a, event), b in table.items():
            if a is s and (actors is None or ACTOR[event] in actors) and b not in paths:
                paths[b] = paths[s] + [event]
                todo.append(b)
    return paths


def can_finish_without_manager(table):
    """Counterexamples: states reachable by anyone from which the reviewer and the
    system alone can never reach a final state."""
    bad = []
    for s, path in reachable(table).items():
        if not any(t in FINAL for t in reachable(table, s, {"reviewer", "system"})):
            bad.append((s, path))
    return bad


# ---------------------------------------------------------------- part 2: two reviewers
def two_reviewers(atomic):
    """Explore every interleaving of two reviewers who each claim one OPEN request. A
    reviewer's steps: 0 read the state; 1 if it was OPEN, write IN_REVIEW and owner; 2
    done. With atomic=True, reading and writing are one step (compare-and-set)."""
    # (pc1, pc2, seen1, seen2, state, owner, mine1, mine2)
    start = (0, 0, None, None, "open", None, False, False)
    seen, todo, explored = {start: []}, deque([start]), 0
    while todo:
        s = todo.popleft()
        explored += 1
        pcs, saw, state, owner, mine = (
            [s[0], s[1]],
            [s[2], s[3]],
            s[4],
            s[5],
            [s[6], s[7]],
        )
        if mine[0] and mine[1]:
            return explored, seen[s]
        for r in (0, 1):
            pc, sw, st, ow, mn = pcs[:], saw[:], state, owner, mine[:]
            if pc[r] == 0 and atomic:
                if st == "open":
                    st, ow, mn[r] = "in review", r + 1, True
                pc[r] = 2
            elif pc[r] == 0:
                sw[r], pc[r] = st, 1
            elif pc[r] == 1:
                if sw[r] == "open":
                    st, ow, mn[r] = "in review", r + 1, True
                pc[r] = 2
            else:
                continue
            t = (pc[0], pc[1], sw[0], sw[1], st, ow, mn[0], mn[1])
            if t not in seen:
                step = "claims" if atomic else ("reads" if pc[r] == 1 else "writes")
                seen[t] = seen[s] + [f"reviewer {r + 1} {step}"]
                todo.append(t)
    return explored, None


if __name__ == "__main__":
    print("Part 1: the life of a review request")
    print("  reachable states:")
    print("    " + ", ".join(s.value for s in reachable(TRANSITIONS)))
    no_expire = {k: v for k, v in TRANSITIONS.items() if k[1] != "expire"}
    for name, table in [
        ("without 'expire'", no_expire),
        ("with 'expire'", TRANSITIONS),
    ]:
        bad = can_finish_without_manager(table)
        found = "; ".join(
            f"stuck in '{s.value}' after {' -> '.join(p)}" for s, p in bad
        )
        print(f"  {name}: " + (found or "property holds"))
    print("Part 2: two reviewers claim the same request")
    for atomic in (False, True):
        n, trace = two_reviewers(atomic)
        how = "compare-and-set" if atomic else "read, then write"
        print(
            f"  {how}: {n} states explored; "
            + ("both own it after:" if trace else "never both own it")
        )
        for step in trace or []:
            print("    " + step)
