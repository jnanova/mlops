"""show_planning.py (Lab 9): Sutton and Barto's Figure 8.2 (Dyna-Q with 0, 5 and 50 planning steps), Figure 8.4
(the blocking maze: Dyna-Q against Dyna-Q+), and UCT for Connect Four: how the root's visits spread over the first
move, and how strength grows with the number of iterations."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

import labplot  # noqa: E402
import rl  # noqa: E402
import planning as P  # noqa: E402

labplot.setup()
print("(a) Dyna-Q on the maze of Example 8.1: steps per episode, 30 runs (alpha 0.1, eps 0.1, gamma 0.95)")
fig, axes = plt.subplots(1, 2, figsize=(11, 3.8))
with rl.Timer() as t:
    for j, n in enumerate((0, 5, 50)):
        st = np.mean([P.dyna_q(P.dyna_maze(), n, 50, seed=r) for r in range(30)], axis=0)
        print("  n = %2d planning steps: episode 1 %.0f, 2 %.0f, 3 %.0f, 10 %.1f, 50 %.1f"
              % (n, st[0], st[1], st[2], st[9], st[49]))
        axes[0].plot(np.arange(2, 51), st[1:], label="%d planning steps" % n, color=labplot.PALETTE[j],
                     ls=labplot.LINES[j])
print("  (the shortest path takes 14 steps; %.0f s)" % t.seconds)
axes[0].set(xlabel="episode", ylabel="steps per episode (30 runs)", ylim=(0, 800), title="Dyna-Q on the maze")
axes[0].legend(fontsize=8)

print("\n(b) The blocking maze (Example 8.2): the wall moves after 1,000 steps; 20 runs, n = 10, alpha 1")
kw = dict(change_at=1000, changed=P.blocking_maze("left"))
with rl.Timer() as t:
    for j, (name, kappa) in enumerate((("Dyna-Q", 0.0), ("Dyna-Q+ (kappa = 1e-4)", 1e-4))):
        cum = np.mean([P.dyna_run(P.blocking_maze("right"), 3000, 10, kappa, seed=r, **kw) for r in range(20)],
                      axis=0)
        print("  %-24s cumulative reward at 1,000 steps %.1f, 1,500 %.1f, 3,000 %.1f"
              % (name, cum[999], cum[1499], cum[-1]))
        axes[1].plot(np.arange(1, 3001), cum, label=name, color=labplot.PALETTE[j], ls=labplot.LINES[j])
print("  (%.0f s)" % t.seconds)
axes[1].axvline(1000, color="0.5", lw=0.8, ls=":")
axes[1].text(1020, 5, "the wall moves", fontsize=8)
axes[1].set(xlabel="time step", ylabel="cumulative reward (20 runs)", title="The blocking maze")
axes[1].legend(fontsize=8)
labplot.save(fig, "lab09_dyna")

print("\n(c) UCT on the empty Connect Four board: the share of the root's visits that each first move receives")
fig, axes = plt.subplots(1, 2, figsize=(11, 3.6))
for j, n in enumerate((300, 3000, 30000)):
    root = P.Node(P.START)
    g = rl.rng(7)
    # the search of P.uct, kept here so that the root can be inspected afterwards
    for _ in range(n):
        node, path = root, [root]
        while not node.untried and node.children:
            node = P.ucb_child(node, 1.4)
            path.append(node)
        if node.untried:
            mv = node.untried.pop(int(g.integers(len(node.untried))))
            node.children[mv] = P.Node(P.play(node.p, mv))
            node = node.children[mv]
            path.append(node)
        res = -P.rollout(node.p, g)
        for nd in reversed(path):
            nd.N += 1
            nd.W += res
            res = -res
    share = np.array([root.children[c].N for c in range(7)]) / n
    value = np.array([root.children[c].W / root.children[c].N for c in range(7)])
    print("  %6d iterations: visits %s;  values %s" % (n, " ".join("%.2f" % x for x in share),
                                                        " ".join("%+.2f" % x for x in value)))
    axes[0].bar(np.arange(7) + 0.27 * (j - 1), share, width=0.27, color=["0.75", "0.45", "0.1"][j],
                label="%s iterations" % format(n, ","))
axes[0].set(xticks=range(7), xticklabels=["col %d" % (c + 1) for c in range(7)], ylabel="share of root visits",
            title="Where UCT looks first (empty board)")
axes[0].legend(fontsize=8)

print("\n(d) UCT against two fixed players, 20 games each (UCT moves first in half of them)")


def match(n_iter, opponent, games, seed):
    g = rl.rng(seed)
    w = d = 0
    for game in range(games):
        p, turn = P.START, game % 2                  # turn 0: UCT to move
        while P.legal(p):
            p = P.play(p, P.uct(p, n_iter, g) if turn == 0 else opponent(p, g))
            turn ^= 1
        if P.won(p):
            w += turn == 1
        else:
            d += 1
    return w / games, d / games


with rl.Timer() as t:
    iters = [10, 30, 100, 300, 1000]
    for j, (oname, opp) in enumerate((("random player", P.random_player), ("win-or-block player", P.greedy_player))):
        rates = []
        for n in iters:
            w, d = match(n, opp, 20, seed=100 + n)
            rates.append(w + d / 2)
            print("  UCT with %4d iterations against the %-20s wins %.2f, draws %.2f" % (n, oname + ":", w, d))
        axes[1].plot(iters, rates, marker="os"[j], label="against the " + oname, color=labplot.PALETTE[j],
                     ls=labplot.LINES[j])
print("  (%.0f s)" % t.seconds)
axes[1].set_xscale("log")
axes[1].set(xlabel="UCT iterations per move (log scale)", ylabel="score (win 1, draw 1/2)", ylim=(0, 1.05),
            title="More search, stronger play (20 games each)")
axes[1].legend(fontsize=8)
labplot.save(fig, "lab09_uct")
