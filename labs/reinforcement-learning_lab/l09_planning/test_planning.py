"""Tests of planning.py (Lab 9). Run: make test (or python3 test_planning.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import rl  # noqa: E402
import planning as P  # noqa: E402

# 9.1
m = P.Model()
m.update((0, 0), 1, 0.0, (1, 0), False)
m.update((0, 0), 2, 1.0, (0, 1), True)
m.update((0, 0), 1, 0.0, (1, 0), False)               # seen again: still one pair
rng = rl.rng(0)
draws = [m.sample(rng) for _ in range(400)]
check(len(m.keys) == 2 and set(draws) == {((0, 0), 1, 0.0, (1, 0), False), ((0, 0), 2, 1.0, (0, 1), True)},
      "two pairs remembered, each sample one of them")
check(120 < sum(d[1] == 1 for d in draws) < 280, "uniform over the pairs")
m.update((0, 0), 2, 0.0, (5, 5), False)
check(m.memory[((0, 0), 2)] == (0.0, (5, 5), False), "the latest outcome replaces the old one")

# 9.2
maze = P.dyna_maze()
check_eq(maze.step((2, 1), 2), ((2, 1), 0.0, False), "a wall stops the move")
check_eq(maze.step((0, 8), 0), ((0, 8), 1.0, True), "at the goal")
s0 = np.mean([P.dyna_q(maze, 0, 30, seed=r) for r in range(5)], axis=0)
s50 = np.mean([P.dyna_q(maze, 50, 30, seed=r) for r in range(5)], axis=0)
check(s50[2:10].mean() < 25 and s0[2:10].mean() > 100, "50 planning steps: near the shortest path (14) by "
      "episode 3; none: still wandering (%.0f against %.0f)" % (s50[2:10].mean(), s0[2:10].mean()))
check(np.array_equal(P.dyna_q(maze, 5, 10, seed=3), P.dyna_q(maze, 5, 10, seed=3)), "repeatable")

# 9.3
kw = dict(change_at=1000, changed=P.blocking_maze("left"))
c0 = np.mean([P.dyna_run(P.blocking_maze("right"), 3000, 10, 0.0, seed=r, **kw) for r in range(4)], axis=0)
cp = np.mean([P.dyna_run(P.blocking_maze("right"), 3000, 10, 1e-4, seed=r, **kw) for r in range(4)], axis=0)
check(np.all(np.diff(c0) >= 0) and c0[999] > 20, "cumulative reward never falls; the first path is found")
check(cp[-1] - cp[1499] > c0[-1] - c0[1499], "after the wall moves, Dyna-Q+ earns more than Dyna-Q")

# Connect Four (given) and 9.4, 9.5
p = P.START
for col in (3, 3, 4, 4, 5, 5):
    p = P.play(p, col)
check(P.won(P.play(p, 6)) and P.won(P.play(p, 2)), "three in a row: either end wins")
root = P.Node(P.START)
root.N = 30
for mv, (n, w) in {0: (10, 5.0), 1: (10, 6.0), 2: (10, 4.0)}.items():
    ch = P.Node(P.play(P.START, mv))
    ch.N, ch.W = n, w
    root.children[mv] = ch
check(P.ucb_child(root, 1.4) is root.children[1], "equal visits: the best average")
root.children[2].N = 1
root.children[2].W = 0.4
check(P.ucb_child(root, 1.4) is root.children[2], "a rarely visited child gets the larger bonus")
check(P.ucb_child(root, 0.0) is root.children[1], "c = 0: the best average only")
check(P.uct(p, 300, rl.rng(1)) in (2, 6), "UCT takes an immediate win")
q = P.START
for col in (0, 6, 1, 6, 2):                      # the first player has 0, 1, 2 on the bottom row
    q = P.play(q, col)
check(P.uct(q, 300, rl.rng(2)) == 3, "UCT blocks three in a row")
wins = 0
g = rl.rng(5)
for game in range(6):
    p, turn = P.START, game % 2
    while P.legal(p):
        p = P.play(p, P.uct(p, 100, g) if turn == 0 else P.random_player(p, g))
        turn ^= 1
    wins += P.won(p) and turn == 1                   # the last mover was UCT
check(wins == 6, "UCT with 100 iterations beats a random player (%d of 6)" % wins)
report("test_planning")
