"""show_dp.py (Lab 4): Sutton and Barto's Figure 4.1 by sweeps; sweeps in place against two arrays; policy iteration
against value iteration on FrozenLake 4 x 4 and 8 x 8, with the success rate of the optimal policy; how fast value
iteration converges; the canteen's optimal ordering policy for three delivery fees."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import gymnasium as gym  # noqa: E402
import numpy as np  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

import envs  # noqa: E402
import labplot  # noqa: E402
import rl  # noqa: E402
import dp  # noqa: E402

labplot.setup()
print("(a) Iterative policy evaluation of the random policy on the 4 x 4 corner grid (Figure 4.1), gamma = 1")
T, R = dp.model(dp.corner_grid(), 16, 4)
rand = np.full((16, 4), 0.25)
fig, axes = plt.subplots(2, 6, figsize=(11, 4.3))
for j, k in enumerate((0, 1, 2, 3, 10, None)):
    if k == 0:
        v = np.zeros(16)
    elif k is None:
        v, n = dp.evaluate(T, R, rand, 1.0, theta=1e-10)
    else:
        v, _ = dp.evaluate(T, R, rand, 1.0, theta=0.0, max_sweeps=k)
    label = "k = %s" % (k if k is not None else "infinity (%d sweeps)" % n)
    print("  %-28s" % label + " | ".join(" ".join("%5.1f" % x for x in row) for row in v.reshape(4, 4)))
    pi = dp.improve(T, R, v, 1.0)
    q = R + T @ v
    ax = axes[0, j]
    ax.imshow(v.reshape(4, 4), cmap="Greys_r", vmin=-30, vmax=5)
    for s in range(16):
        ax.text(s % 4, s // 4, "%.1f" % v[s], ha="center", va="center", fontsize=7)
    ax.set_title("k = %s" % (k if k is not None else "∞"), fontsize=9)
    ax = axes[1, j]
    ax.imshow(np.isin(np.arange(16), [0, 15]).reshape(4, 4), cmap="Greys", vmin=0, vmax=3)
    for s in range(1, 15):
        best = np.flatnonzero(np.isclose(q[s], q[s].max()))
        ax.text(s % 4, s // 4, "".join(envs.ARROWS[a] for a in best), ha="center", va="center", fontsize=7)
    for ax in axes[:, j]:
        ax.set(xticks=[], yticks=[])
        ax.grid(False)
axes[0, 0].set_ylabel("v_k", fontsize=9)
axes[1, 0].set_ylabel("greedy for v_k", fontsize=9)
labplot.save(fig, "lab04_fig41")
for in_place in (False, True):
    _, n = dp.evaluate(T, R, rand, 1.0, theta=1e-4, in_place=in_place)
    print("  to theta = 1e-4: %d sweeps %s" % (n, "in place" if in_place else "with two arrays"))

print("\n(b) Policy iteration against value iteration on FrozenLake (slippery), gamma = 0.99")
lakes = {}
for name in ("FrozenLake-v1", "FrozenLake8x8-v1"):
    env = gym.make(name)
    nS = env.observation_space.n
    Tl, Rl = dp.model(env.unwrapped.P, nS, 4)
    with rl.Timer() as t1:
        pi_p, v_p, it = dp.policy_iteration(Tl, Rl, 0.99)
    with rl.Timer() as t2:
        v_v, pi_v, deltas = dp.value_iteration(Tl, Rl, 0.99, theta=1e-10)
    desc = env.unwrapped.desc.astype(str).ravel()
    live = (desc != "H") & (desc != "G")
    q = Rl + 0.99 * Tl @ v_p
    differ = np.flatnonzero((pi_p.argmax(axis=1) != pi_v.argmax(axis=1)) & live)
    tie = all(np.isclose(q[s, pi_v[s].argmax()], q[s].max(), atol=1e-9) for s in differ)
    goal = np.flatnonzero(desc == "G")[0]
    Rg = np.zeros_like(Rl)                         # reward 1 for reaching the goal, gamma = 1: P(reach the goal)
    for s in range(nS):
        for a in range(4):
            Rg[s, a] = sum(p for p, s2, r, d in env.unwrapped.P[s][a] if s2 == goal and d)
    reach = dp.solve(Tl, Rg, pi_v, 1.0)
    rets = rl.evaluate(name, lambda s, a=pi_v.argmax(axis=1): int(a[s]), episodes=10_000)
    m, lo, hi = rl.mean_ci(np.array(rets))
    print("  %-17s policy iteration: %2d iterations (%.3f s); value iteration: %3d sweeps (%.3f s); max |v difference| "
          "%.1e; the two policies differ in %d non-terminal state(s)%s" % (
              name, it, t1.seconds, len(deltas), t2.seconds, np.abs(v_p - v_v).max(), len(differ),
              ", where two actions tie" if len(differ) and tie else ""))
    print("  %-17s v*(start) = %.3f; P(reach the goal, no time limit) = %.3f; 10,000 episodes with the %d-step limit: "
          "%.3f (95%% CI %.3f to %.3f)" % ("", v_v[0], reach[0], env.spec.max_episode_steps, m, lo, hi))
    lakes[name] = (desc, v_v, pi_v, deltas, Tl, Rl)

desc, v8, pi8, _, _, _ = lakes["FrozenLake8x8-v1"]
fig, ax = plt.subplots(figsize=(5.4, 5.4))
shade = np.where(desc == "H", np.nan, v8).reshape(8, 8)
ax.imshow(shade, cmap="Greys", vmin=0, vmax=2.2)
for s in range(64):
    i, j = divmod(s, 8)
    if desc[s] == "H":
        ax.add_patch(plt.Rectangle((j - 0.5, i - 0.5), 1, 1, color="0.15"))
        ax.text(j, i, "H", color="white", ha="center", va="center", fontsize=9)
    elif desc[s] == "G":
        ax.text(j, i, "G", ha="center", va="center", fontsize=11, fontweight="bold")
    else:
        ax.text(j, i - 0.18, envs.ARROWS[pi8[s].argmax()], ha="center", va="center", fontsize=11)
        ax.text(j, i + 0.25, "%.2f" % v8[s], ha="center", va="center", fontsize=6.5)
ax.set(xticks=[], yticks=[], title="FrozenLake 8 x 8: v* and an optimal action")
ax.grid(False)
labplot.save(fig, "lab04_lake")

print("\n(c) How fast value iteration converges: the largest change of each sweep")
fig, ax = plt.subplots(figsize=(6.4, 3.8))
runs = {"FrozenLake 8 x 8, gamma = 0.9": dp.value_iteration(*lakes["FrozenLake8x8-v1"][4:6], 0.9)[2],
        "FrozenLake 8 x 8, gamma = 0.99": lakes["FrozenLake8x8-v1"][3]}
c = envs.Canteen()
Tc, Rc = dp.model(c.P, 21, 21)
runs["canteen, gamma = 0.99"] = dp.value_iteration(Tc, Rc, 0.99, theta=1e-10)[2]
for j, (label, d) in enumerate(runs.items()):
    print("  %-32s %4d sweeps to 1e-10; change after 50 sweeps %.1e, after 150 %.1e"
          % (label, len(d), d[49], d[149]))
    ax.semilogy(np.arange(1, len(d) + 1), d, label=label, color=labplot.PALETTE[j], ls=labplot.LINES[j])
k = np.arange(1, 2700)
ax.semilogy(k, 100 * 0.99 ** k, color="0.5", lw=0.8, ls=":", label="100 x 0.99^k, for comparison")
ax.set(xlabel="sweep", ylabel="largest change of v (log scale)", title="Value iteration is a contraction",
       ylim=(1e-11, 1e3))
ax.legend(fontsize=8)
labplot.save(fig, "lab04_vi")

print("\n(d) The canteen's optimal policy (gamma = 0.99) for three delivery fees")
fig, ax = plt.subplots(figsize=(6.4, 3.8))
for j, fee in enumerate((0, 40, 80)):
    c = envs.Canteen(fee=fee)
    Tc, Rc = dp.model(c.P, 21, 21)
    v, pi, d = dp.value_iteration(Tc, Rc, 0.99, theta=1e-8)
    a = pi.argmax(axis=1)
    rule = dp.reorder_rule(a)
    print("  fee Rs %2d: orders %s; rule (s, S) = %s; v*(0) = Rs %.1f, (1 - gamma) v*(0) = Rs %.2f a day"
          % (fee, " ".join(str(x) for x in a[:10]) + " ...", rule, v[0], 0.01 * v[0]))
    ax.plot(np.arange(21), np.arange(21) + a, marker="osD"[j], ms=4, label="fee Rs %d: %s" % (
        fee, "order up to %d when %d or fewer are left" % (rule[1], rule[0])), color=labplot.PALETTE[j],
        ls=labplot.LINES[j])
ax.plot([0, 20], [0, 20], color="0.6", lw=0.8, label="no order")
ax.set(xlabel="packets left at closing time", ylabel="packets on the shelf next morning",
       title="The canteen's optimal policies", xticks=range(0, 21, 2), yticks=range(0, 21, 2))
ax.legend(fontsize=8)
labplot.save(fig, "lab04_canteen")
