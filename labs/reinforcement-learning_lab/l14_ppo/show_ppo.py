"""show_ppo.py (Lab 14): PPO on CartPole-v1 (three seeds), Acrobot-v1 and Pendulum-v1 (a Gaussian policy), with the
diagnostics of the updates, and five ablations on CartPole (one seed each, so read them as hints, not results).
About four minutes on one CPU thread."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

import labplot  # noqa: E402
import rl  # noqa: E402
import ppo  # noqa: E402

labplot.setup()
rl.threads()
print(rl.show_device())
fig, axes = plt.subplots(2, 3, figsize=(14, 7))
runs = [("CartPole-v1", 100_000, s) for s in range(3)] + [("Acrobot-v1", 100_000, 0), ("Pendulum-v1", 150_000, 0)]
results = {}
for env_id, steps, seed in runs:
    with rl.Timer() as t:
        out = ppo.train(env_id, steps, seed=seed, **ppo.CONFIGS[env_id])
    ev = ppo.evaluate(out["net"], env_id)
    results.setdefault(env_id, []).append(out)
    d = out["diag"]
    print("  %-12s seed %d, %d steps: %4d episodes; last 20 episodes %7.1f; deterministic policy over 10 episodes "
          "%7.1f; clipped share first/last update %.2f/%.2f; approx. KL %.4f/%.4f  (%.0f s)"
          % (env_id, seed, steps, len(out["returns"]), np.mean(out["returns"][-20:]), np.mean(ev), d[0]["clipped"],
             d[-1]["clipped"], d[0]["kl"], d[-1]["kl"], t.seconds))
for ax, env_id in zip(axes[0], ("CartPole-v1", "Acrobot-v1", "Pendulum-v1")):
    for j, out in enumerate(results[env_id]):
        ax.plot(out["ends"], rl.smooth(np.array(out["returns"]), 20), lw=1, color=labplot.PALETTE[j],
                ls=labplot.LINES[j], label="seed %d" % j)
    ax.set(xlabel="environment steps (thousands)", ylabel="episode return (smoothed over 20)", title="PPO on " + env_id)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: "%d" % (v / 1000)))
    if env_id == "CartPole-v1":
        ax.legend(fontsize=7)
out = results["Pendulum-v1"][0]
axes[1, 0].plot([d["entropy"] for d in out["diag"]], color=labplot.PALETTE[0])
axes[1, 0].set(xlabel="update", ylabel="entropy of the Gaussian policy", title="Pendulum: the policy narrows")
cp = results["CartPole-v1"][0]
axes[1, 1].plot([d["clipped"] for d in cp["diag"]], label="share of ratios clipped", color=labplot.PALETTE[0])
axes[1, 1].plot([10 * d["kl"] for d in cp["diag"]], label="10 x approximate KL", color=labplot.PALETTE[1], ls="--")
axes[1, 1].set(xlabel="update", title="CartPole, seed 0: how far each update moves")
axes[1, 1].legend(fontsize=7)

print("\nAblations on CartPole-v1, seed 0, 100,000 steps")
base = ppo.CONFIGS["CartPole-v1"]
ablations = {"as configured": {}, "no clipping": {"clip": 1e9}, "raw advantages": {"norm_adv": False},
             "lambda = 1": {"lam": 1.0}, "lambda = 0": {"lam": 0.0}, "10 epochs": {"epochs": 10}}
names, finals = [], []
for name, change in ablations.items():
    with rl.Timer() as t:
        o = cp if not change else ppo.train("CartPole-v1", 100_000, seed=0, **dict(base, **change))
    ev = np.mean(ppo.evaluate(o["net"], "CartPole-v1"))
    names.append(name)
    finals.append(np.mean(o["returns"][-20:]))
    print("  %-16s last 20 episodes %6.1f; deterministic policy %6.1f; largest approximate KL of an update %.3f  "
          "(%.0f s)" % (name, np.mean(o["returns"][-20:]), ev, max(d["kl"] for d in o["diag"]), t.seconds))
axes[1, 2].barh(names, finals, color="0.45")
axes[1, 2].invert_yaxis()
axes[1, 2].set(xlabel="mean return of the last 20 training episodes", xlim=(0, 520),
               title="CartPole ablations (one seed each)")
labplot.save(fig, "lab14_ppo")
