"""planning.py (Lab 9): planning with a learnt model and planning at decision time. Dyna-Q on Sutton and Barto's
maze (Example 8.1), Dyna-Q+ on the blocking maze (Example 8.2), and Monte Carlo tree search (UCT) for Connect Four.

The mazes: a 6 x 9 grid; actions 0 up, 1 down, 2 right, 3 left; a move into a wall or off the grid stays put;
reaching the goal earns +1 and ends the episode (the agent goes back to the start); every other step earns 0.

    Maze(walls, start, goal)          a maze; .step(s, a) -> (s2, r, done); states are (row, col)          (given)
    dyna_maze(), blocking_maze()       Example 8.1's maze; Example 8.2's, whose wall moves after 1,000 steps (given)
    Model()                            a deterministic model learnt from experience:
        .update(s, a, r, s2, done)         remember what (s, a) led to
        .sample(rng)                       a remembered (s, a, r, s2, done), uniformly over the pairs seen
    dyna_q(maze, n, episodes, alpha=0.1, eps=0.1, gamma=0.95, seed=0)   Dyna-Q: one real step, then n planning
                                       updates from the model; returns the steps of each episode
    dyna_run(maze, steps, n, kappa, alpha=1.0, eps=0.1, gamma=0.95, seed=0, change_at=None)   Dyna-Q (kappa 0)
                                       or Dyna-Q+ for a fixed number of steps; returns the cumulative reward
Connect Four (6 rows, 7 columns; a position is (stones of the player to move, all stones, moves made); given):
    START, legal(p), play(p, col), won(p), rollout(p, rng), random_player, greedy_player
    ucb_child(node, c)                 the child with the largest Q/N + c sqrt(ln N_parent / N_child)
    uct(p, iterations, rng, c=1.4)     UCT: select, expand, roll out, back up; returns the most visited move
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import rl  # noqa: E402

MOVES = [(-1, 0), (1, 0), (0, 1), (0, -1)]


class Maze:
    def __init__(self, walls, start, goal, rows=6, cols=9):
        self.walls, self.start, self.goal = set(walls), start, goal
        self.rows, self.cols = rows, cols

    def step(self, s, a):
        r, c = s[0] + MOVES[a][0], s[1] + MOVES[a][1]
        if not (0 <= r < self.rows and 0 <= c < self.cols) or (r, c) in self.walls:
            r, c = s
        if (r, c) == self.goal:
            return (r, c), 1.0, True
        return (r, c), 0.0, False


def dyna_maze():
    return Maze([(1, 2), (2, 2), (3, 2), (4, 5), (0, 7), (1, 7), (2, 7)], (2, 0), (0, 8))


def blocking_maze(open_side="right"):
    """the wall fills row 3 except one cell: column 8 at first (open on the right), later column 0"""
    cols = range(0, 8) if open_side == "right" else range(1, 9)
    return Maze([(3, c) for c in cols], (5, 3), (0, 8))


def _eps_greedy(q, eps, rng):
    if rng.random() < eps:
        return int(rng.integers(len(q)))
    best = np.flatnonzero(q == q.max())
    return int(best[rng.integers(len(best))])


class Model:
    def __init__(self):
        self.memory = {}
        self.keys = []

    def update(self, s, a, r, s2, done):
        # TODO 9.1a: A learnt model: recording what happened
        raise NotImplementedError("TODO 9.1a")

    def sample(self, rng):
        # TODO 9.1b: A learnt model: replaying what happened
        raise NotImplementedError("TODO 9.1b")


def dyna_q(maze, n, episodes, alpha=0.1, eps=0.1, gamma=0.95, seed=0):
    rng = rl.rng(seed)
    Q = np.zeros((maze.rows, maze.cols, 4))
    model = Model()
    steps = np.zeros(episodes, dtype=int)
    for i in range(episodes):
        s = maze.start
        done = False
        while not done:
            # TODO 9.2: Dyna-Q
            raise NotImplementedError("TODO 9.2")
            s = s2
            steps[i] += 1
    return steps


def dyna_run(maze, steps, n, kappa, alpha=1.0, eps=0.1, gamma=0.95, seed=0, change_at=None, changed=None):
    """returns cum (steps,): the reward earned up to each step. With change_at, the maze becomes `changed` then.
    Dyna-Q+: in planning, the reward of a pair last tried tau steps ago is r + kappa sqrt(tau); its model also
    holds every action of a state seen, the untried ones leading back to the state with reward 0"""
    rng = rl.rng(seed)
    Q = np.zeros((maze.rows, maze.cols, 4))
    model = Model()
    last = {}
    cum = np.zeros(steps)
    total, s = 0.0, maze.start
    for t in range(steps):
        if change_at is not None and t == change_at:
            maze = changed
        a = _eps_greedy(Q[s], eps, rng)
        s2, r, done = maze.step(s, a)
        total += r
        cum[t] = total
        Q[s][a] += alpha * (r + (0.0 if done else gamma * Q[s2].max()) - Q[s][a])
        # TODO 9.3: Dyna-Q+: a bonus for what has not been tried for a long time
        raise NotImplementedError("TODO 9.3")
        s = maze.start if done else s2
    return cum


# ------------------------------------------------------------------ Connect Four, on bitboards (given)
# Column c holds bits 7c .. 7c + 5 (bottom to top); bit 7c + 6 is always empty, so that lines do not wrap.
H, W = 6, 7
BOTTOM = [1 << (7 * c) for c in range(W)]
TOP = [1 << (7 * c + 5) for c in range(W)]
START = (0, 0, 0)


def legal(p):
    return [c for c in range(W) if not p[1] & TOP[c]] if not won(p) and p[2] < H * W else []


def play(p, col):
    cur, mask, n = p
    mask2 = mask | (mask + BOTTOM[col])
    mover = cur | (mask2 ^ mask)
    return (mask2 ^ mover, mask2, n + 1)             # now from the side of the player to move next


def won(p):
    """has the player who just moved made four in a row?"""
    stones = p[0] ^ p[1]
    for shift in (1, 7, 6, 8):
        m = stones & (stones >> shift)
        if m & (m >> (2 * shift)):
            return True
    return False


def rollout(p, rng):
    """random moves to the end: +1 if the player to move at p wins, -1 if they lose, 0 for a draw"""
    sign = 1
    while True:
        if won(p):
            return -sign                             # the player who just moved won
        moves = legal(p)
        if not moves:
            return 0
        p = play(p, moves[int(rng.integers(len(moves)))])
        sign = -sign


def random_player(p, rng):
    m = legal(p)
    return m[int(rng.integers(len(m)))]


def greedy_player(p, rng):
    """wins at once if it can, blocks the opponent's immediate win if it must, else plays at random"""
    moves = legal(p)
    for c in moves:
        if won(play(p, c)):
            return c
    opp = (p[0] ^ p[1], p[1], p[2])                  # the opponent's view of the same board
    for c in moves:
        if won(play(opp, c)):
            return c
    return moves[int(rng.integers(len(moves)))]


class Node:
    def __init__(self, p):
        self.p = p
        self.children = {}                           # move -> Node
        self.untried = legal(p)
        self.N = 0
        self.W = 0.0                                 # total result for the player who moved INTO this node


def ucb_child(node, c):
    # TODO 9.4: Choosing a child by its upper confidence bound
    raise NotImplementedError("TODO 9.4")


def uct(p, iterations, rng, c=1.4):
    root = Node(p)
    for _ in range(iterations):
        # TODO 9.5: UCT: select, expand, roll out, back up
        raise NotImplementedError("TODO 9.5")
    return max(root.children, key=lambda m: root.children[m].N)
