"""sched.py: interval scheduling by earliest finish time (Session 21), as sched.c. A request is a tuple
(start, end, id) for the half-open interval [start, end)."""


def schedule(reqs):
    """The ids of a largest set of pairwise compatible requests, in order of time: the requests sorted by end
    (equal ends by start, then by id), and each one taken that starts when the last one taken has ended."""
    order = sorted(reqs, key=lambda q: (q[1], q[0], q[2]))
    out = []
    # TODO 21.5: Take each request, in order of end, that starts at or after the end of the last one taken
    raise NotImplementedError("TODO 21.5")
    return out


def schedule_brute(reqs):
    """The size of a largest compatible set, by a search of every compatible subset: a check for small n."""
    s = sorted(reqs, key=lambda q: q[0])

    def best_from(i, last):
        while i < len(s) and s[i][0] < last:
            i += 1
        if i == len(s):
            return 0
        return max(1 + best_from(i + 1, s[i][1]), best_from(i + 1, last))
    return best_from(0, float("-inf"))
