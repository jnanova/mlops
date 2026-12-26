"""sched.py (Lab 10, given): runs transactions side by side, in an order you choose.

A transaction is written as a Python generator that takes a connection: it runs some SQL, then `yield`s, runs some
more, yields again, and finally returns its result. run(schedule, sessions) starts each session in its own thread
and lets them take their steps in the order of the letters of schedule: "ABAB" means one step of A, one of B, one
of A, one of B. A step that waits for a lock is left waiting (the schedule goes on with the other session) and is
noted in the log; it finishes when the lock is released. When the schedule ends, every session is run to its end.

    run("ABAB", {"A": (conn_a, gen_a), "B": (conn_b, gen_b)}) -> (results, log)
results maps each session to ("ok", returned value) or ("error", SQLSTATE); after an error the session's
connection is rolled back. log lists what happened, in order. finish(gen) runs one transaction alone to its end.
"""
import queue
import threading

import psycopg

WAIT = 0.4             # seconds before a step that has not finished is taken to be waiting for a lock


class _Session(threading.Thread):
    def __init__(self, name, conn, gen):
        super().__init__(daemon=True)
        self.name, self.conn, self.gen = name, conn, gen
        self.go, self.done = queue.Queue(), queue.Queue()
        self.steps = 0

    def run(self):
        while self.go.get():
            try:
                next(self.gen)
                self.steps += 1
                self.done.put(("step", None))
            except StopIteration as e:
                self.done.put(("ok", e.value))
                return
            except psycopg.Error as e:
                self.conn.rollback()
                self.done.put(("error", e.sqlstate))
                return
            except Exception as e:                 # a step not written yet, or a mistake: raised in the caller
                self.conn.rollback()
                self.done.put(("exception", e))
                return


def run(schedule, sessions):
    ss = {k: _Session(k, c, g) for k, (c, g) in sessions.items()}
    for s in ss.values():
        s.start()
    results, log, waiting = {}, [], set()

    def collect(k, timeout):
        try:
            kind, val = ss[k].done.get(timeout=timeout)
        except queue.Empty:
            return False
        waiting.discard(k)
        if kind == "exception":
            raise val
        if kind == "step":
            log.append("%s: step %d done" % (k, ss[k].steps))
        else:
            results[k] = (kind, val)
            log.append("%s: %s %s" % (k, "finished, returned" if kind == "ok" else "ERROR", val))
        return True

    for k in schedule:
        if k in results:
            continue
        if k in waiting:
            log.append("%s: still waiting" % k)
        else:
            ss[k].go.put(True)
            if not collect(k, WAIT):
                waiting.add(k)
                log.append("%s: waits for a lock" % k)
        for j in sorted(waiting - {k}):
            collect(j, 0.05)
    for k in sorted(ss):
        while k not in results:
            if k not in waiting:
                ss[k].go.put(True)
            waiting.add(k)
            collect(k, None)
    return results, log


def finish(gen):
    """Runs a transaction alone, from start to end, and returns its result."""
    try:
        while True:
            next(gen)
    except StopIteration as e:
        return e.value
