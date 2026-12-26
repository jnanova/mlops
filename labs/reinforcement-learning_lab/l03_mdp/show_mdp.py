"""show_mdp.py (Lab 3): the gridworld's values for the random and the optimal policy (Sutton and Barto's Figures
3.2 and 3.5), the Bellman optimality check, the canteen's model against simulated days, three ordering policies,
and what cutting episodes off at a time limit does to the estimate of a value."""
import os
import sys
import warnings

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import gymnasium as gym  # noqa: E402
import numpy as np  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from gymnasium.utils.env_checker import check_env  # noqa: E402

import labplot  # noqa: E402
import rl  # noqa: E402
import mdp  # noqa: E402

labplot.setup()
mdp.register()
print("(a) The two environments")
for name in ("CourseGrid-v0", "Canteen-v0"):
    env = gym.make(name)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        check_env(env.unwrapped)
    print("  %-14s passes Gymnasium's check_env: observations %s, actions %s, time limit %d steps"
          % (name, env.observation_space, env.action_space, env.spec.max_episode_steps))
env = gym.make("CourseGrid-v0")
s, _ = env.reset(seed=0)
env.action_space.seed(0)                            # the random moves too: the same walk every run
n, term, trunc, ret = 0, False, False, 0.0
while not (term or trunc):
    s, r, term, trunc, _ = env.step(env.action_space.sample())
    n += 1
    ret += r
print("  a random walk in the gridworld: %d steps, return %+.0f, terminated %s, truncated %s" % (n, ret, term, trunc))

print("\n(b) The random policy's values, gamma = 0.9 (Sutton and Barto, Figure 3.2)")
g = mdp.GridWorld()
T, R = mdp.model(g.P, 25, 4)
v_rand = mdp.evaluate(T, R, np.full((25, 4), 0.25), 0.9)
for row in v_rand.reshape(5, 5):
    print("  " + " ".join("%5.1f" % x for x in row))

print("\n(c) The Bellman optimality check")
book = np.array([22.0, 24.4, 22.0, 19.4, 17.5, 19.8, 22.0, 19.8, 17.8, 16.0, 17.8, 19.8, 17.8, 16.0, 14.4,
                 16.0, 17.8, 16.0, 14.4, 13.0, 14.4, 16.0, 14.4, 13.0, 11.7])
print("  the random policy:                    gap %.2f" % mdp.optimality_gap(T, R, v_rand, 0.9))
print("  the book's v*, rounded to one decimal: gap %.3f" % mdp.optimality_gap(T, R, book, 0.9))
pi_star = mdp.greedy(mdp.q_from_v(T, R, book, 0.9))
v_star = mdp.evaluate(T, R, pi_star, 0.9)
print("  the greedy policy of that v*, evaluated exactly: gap %.1e, so it is optimal; v*(A) = %.3f, v*(B) = %.3f"
      % (mdp.optimality_gap(T, R, v_star, 0.9), v_star[1], v_star[3]))
q_star = mdp.q_from_v(T, R, v_star, 0.9)
ties = (np.isclose(q_star, q_star.max(axis=1, keepdims=True), atol=1e-9)).sum(axis=1)
print("  states where more than one action is optimal: %d of 25" % (ties > 1).sum())

fig, axes = plt.subplots(1, 2, figsize=(9, 4.2))
for ax, v, title in ((axes[0], v_rand, "The random policy: v_pi"), (axes[1], v_star, "The optimal policy: v*")):
    ax.imshow(v.reshape(5, 5), cmap="Greys", vmin=v.min(), vmax=v.max() + 0.9 * (v.max() - v.min()))
    for s in range(25):
        i, j = divmod(s, 5)
        ax.text(j, i - (0.18 if v is v_star else 0), "%.1f" % v[s], ha="center", va="center", fontsize=9)
        if v is v_star:
            best = np.flatnonzero(np.isclose(q_star[s], q_star[s].max(), atol=1e-9))
            ax.text(j, i + 0.22, "".join(mdp.ARROWS[a] for a in best) if len(best) < 4 else "any",
                    ha="center", va="center", fontsize=10)
    for s, lab in ((1, "A"), (3, "B"), (21, "A'"), (13, "B'")):
        i, j = divmod(s, 5)
        ax.text(j - 0.42, i - 0.36, lab, fontsize=7, fontweight="bold")
    ax.set(title=title, xticks=[], yticks=[])
    ax.grid(False)
labplot.save(fig, "lab03_grid")

print("\n(d) The canteen: its model against simulated days")
c = mdp.Canteen()
Tc, Rc = mdp.model(c.P, 21, 21)
ce = mdp.Canteen()
for s0, a0 in ((0, 12), (3, 5), (10, 0)):
    rs = []
    for i in range(20_000):
        ce.reset(seed=50_000 + i, options={"stock": s0})
        rs.append(ce.step(a0)[1])
    m, lo, hi = rl.mean_ci(np.array(rs))
    print("  %2d left, order %2d: R from the model %7.2f; 20,000 simulated days %7.2f (95%% CI %.2f to %.2f)"
          % (s0, a0, Rc[s0, a0], m, lo, hi))
policies = {"order 6 every evening": lambda s: 6,
            "order up to 12 every evening": lambda s: max(0, 12 - s),
            "order up to 17 when 2 or fewer are left": lambda s: 17 - s if s <= 2 else 0}
print("  three policies, gamma = 0.99, starting from an empty shelf:")
values = {}
for label, f in policies.items():
    p = np.zeros((21, 21))
    p[np.arange(21), [f(s) for s in range(21)]] = 1
    values[label] = mdp.evaluate(Tc, Rc, p, 0.99)
    print("    %-42s v(0) = Rs %7.1f   (1 - gamma) v(0) = Rs %5.2f a day" % (label, values[label][0],
                                                                         0.01 * values[label][0]))
fig, axes = plt.subplots(3, 1, figsize=(7, 5.4), sharex=True)
for j, (ax, (label, f)) in enumerate(zip(axes, policies.items())):
    ce.reset(seed=5)                                    # the same demands for each policy
    s, shelf, left, profit = 0, [], [], 0.0
    for day in range(40):
        a = f(s)
        shelf.append(min(s + a, 20))
        s, r, _, _, info = ce.step(a)
        left.append(s)
        profit += r
    days = np.arange(1, 41)
    ax.bar(days, shelf, width=0.8, color="0.85", label="on the shelf in the morning")
    ax.bar(days, left, width=0.8, color=labplot.PALETTE[j], label="left at closing time")
    ax.set(ylim=(0, 21), ylabel="packets", title="%s: profit Rs %.0f in 40 days" % (label, profit))
    ax.title.set_fontsize(9)
axes[0].legend(fontsize=7, loc="upper right", ncol=2)
axes[-1].set_xlabel("day")
labplot.save(fig, "lab03_canteen")

print("\n(e) Cutting episodes off: the value of an empty shelf under the (s, S) policy, gamma = 0.99")
f = policies["order up to 17 when 2 or fewer are left"]
v_true = values["order up to 17 when 2 or fewer are left"]
limits = [10, 30, 90, 180, 365]
plain, tail = [], []
for L in limits:
    envc = gym.make("Canteen-v0", max_episode_steps=L)
    plain.append(mdp.rollout_value(envc, f, 0.99, 200, seed=0))
    tail.append(mdp.rollout_value(envc, f, 0.99, 200, seed=0, tail=v_true))
    print("  time limit %3d days: plain returns %7.1f   with the tail value %7.1f   (linear solve %7.1f; "
          "gamma^T = %.2f)" % (L, plain[-1], tail[-1], v_true[0], 0.99 ** L))
fig, ax = plt.subplots(figsize=(6.4, 3.6))
ax.plot(limits, plain, marker="o", label="plain discounted returns", color=labplot.PALETTE[0], ls=labplot.LINES[0])
ax.plot(limits, tail, marker="s", label="plus gamma^T v(s_T) at the cut", color=labplot.PALETTE[1],
        ls=labplot.LINES[1])
ax.axhline(v_true[0], color="0.4", lw=2.5, alpha=0.5, label="v(0) by the linear solve")
ax.set(xlabel="time limit (days)", ylabel="estimate of v(0) (Rs)", title="Truncated is not terminated")
ax.legend(fontsize=8)
labplot.save(fig, "lab03_truncation")
