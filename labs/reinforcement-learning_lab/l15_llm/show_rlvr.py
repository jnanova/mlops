"""show_rlvr.py (Lab 15): reinforcement learning with verifiable rewards on the course's adder.

(a) the pretrained model: right greedily and when sampled, on problems with and without a carry; how its probability
    is spread over the answers to one problem with a carry;
(b) GRPO with the exact verifier, three seeds, 150 steps of 64 prompts x 8 answers;
(c) GRPO with the verifier that checks only the last digit;
(d) the strength of the KL penalty (beta 0, 0.02, 0.5 and 2), seed 0;
(e) pass@k for k = 1 to 16 before and after.
About 4 minutes on one CPU thread."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import torch  # noqa: E402

import labplot  # noqa: E402
import rl  # noqa: E402
import adder as A  # noqa: E402
import rlvr as R  # noqa: E402

labplot.setup()
rl.threads()
print(rl.show_device())
train, test = A.split()
carry = A.is_carry(test)
base = A.load()
print("The adder: %d parameters; %d problems for training, %d for testing (%.0f%% of them with a carry)"
      % (sum(p.numel() for p in base.parameters()), len(train), len(test), 100 * carry.mean()))


@torch.no_grad()
def answer_probs(model, pair):
    """The probability of every well-formed answer 0-198 to one problem (from 15.1)."""
    a, b = pair
    rows = [A.encode("%02d+%02d=%d$" % (a, b, c)) for c in range(199)]
    x = torch.full((len(rows), A.L), A.PAD, dtype=torch.long)
    for i, r in enumerate(rows):
        x[i, :len(r)] = torch.tensor(r)
    logp, mask = R.answer_logp(model, x)
    return logp.sum(dim=1).exp().numpy()


print("\n(a) The pretrained model on the 2,000 test problems (16 answers sampled for each)")
c0, g0 = R.report(base, test, "pretrained")
sampled0 = c0 / 16
print("  sampled answers right: with a carry %.3f, without %.3f" % (sampled0[carry].mean(), sampled0[~carry].mean()))
ex = next(p for p, c in zip(test, carry) if c and p[0] >= 20 and p[1] >= 20)
p0 = answer_probs(base, ex)
s = ex[0] + ex[1]
print("  %02d+%02d=: probability of %d (right) %.3f, of %d (the carry forgotten) %.3f, of anything else %.3f"
      % (ex[0], ex[1], s, p0[s], s - 10, p0[s - 10], 1 - p0[s] - p0[s - 10]))

print("\n(b) GRPO with the exact verifier (beta 0.02): three seeds")
runs = {}
for seed in range(3):
    with rl.Timer() as t:
        pol, h = R.grpo(base, seed=seed)
    runs[("exact", seed)] = (pol, h)
    print("  seed %d: mean reward, steps 1-10 %.3f, 141-150 %.3f; KL per answer at the end %.3f  (%.0f s)"
          % (seed, np.mean(h["reward"][:10]), np.mean(h["reward"][-10:]), np.mean(h["kl"][-10:]), t.seconds))
    c, g = R.report(pol, test, "after GRPO, exact verifier, seed %d" % seed)
    if seed == 0:
        c_exact, p_exact = c, answer_probs(pol, ex)
print("  %02d+%02d= after (seed 0): probability of %d %.3f, of %d %.3f"
      % (ex[0], ex[1], s, p_exact[s], s - 10, p_exact[s - 10]))

print("\n(c) GRPO with the verifier that checks only the last digit (beta 0.02, seed 0)")
with rl.Timer() as t:
    pol_ld, h_ld = R.grpo(base, reward="last digit", seed=0)
print("  mean reward, steps 1-10 %.3f, 141-150 %.3f; answers exactly right, steps 1-10 %.3f, 141-150 %.3f  (%.0f s)"
      % (np.mean(h_ld["reward"][:10]), np.mean(h_ld["reward"][-10:]), np.mean(h_ld["exact"][:10]),
         np.mean(h_ld["exact"][-10:]), t.seconds))
c_ld, _ = R.report(pol_ld, test, "after GRPO, last-digit verifier")

print("\n(d) The strength of the KL penalty (exact verifier, seed 0)")
betas = [0.0, 0.02, 0.5, 2.0]
kl_end, carry_right = [], []
for beta in betas:
    with rl.Timer() as t:
        pol, h = (runs[("exact", 0)] if beta == 0.02 else R.grpo(base, beta=beta, seed=0))
    c = R.evaluate(pol, test)
    kl_end.append(np.mean(h["kl"][-10:]))
    carry_right.append((c[carry] / 16).mean())
    runs[("beta", beta)] = (pol, h)
    print("  beta %-4g KL per answer at the end %.3f; sampled answers right on carry problems %.3f  (%.0f s)"
          % (beta, kl_end[-1], carry_right[-1], t.seconds))

ks = np.arange(1, 17)
curves = {name: [R.pass_at_k(16, c, k).mean() for k in ks]
          for name, c in (("pretrained", c0), ("after GRPO, exact verifier", c_exact),
                          ("after GRPO, last-digit verifier", c_ld))}
print("\n(e) pass@k on the test problems: k = 1, 2, 4, 8, 16")
for name, v in curves.items():
    print("  %-32s %s" % (name, " ".join("%.3f" % v[k - 1] for k in (1, 2, 4, 8, 16))))

fig, axes = plt.subplots(2, 3, figsize=(14, 7.6))
ax = axes[0, 0]
for seed in range(3):
    ax.plot(rl.smooth(runs[("exact", seed)][1]["reward"], 10), color=labplot.PALETTE[0], ls=labplot.LINES[0], lw=1,
            label="exact verifier: reward (3 seeds)" if seed == 0 else None)
ax.plot(rl.smooth(h_ld["reward"], 10), color=labplot.PALETTE[1], ls=labplot.LINES[1], lw=1.5,
        label="last-digit verifier: reward")
ax.plot(rl.smooth(h_ld["exact"], 10), color=labplot.PALETTE[2], ls=labplot.LINES[2], lw=1.5,
        label="last-digit verifier: answers right")
ax.set(xlabel="GRPO step", ylabel="share of sampled answers (smoothed over 10)", ylim=(0.5, 1.02),
       title="What the verifier says, and what is true")
ax.legend(fontsize=7, loc="lower right")

ax = axes[0, 1]
for j, beta in enumerate(betas):
    ax.plot(rl.smooth(runs[("beta", beta)][1]["kl"], 10), color=labplot.PALETTE[j], ls=labplot.LINES[j], lw=1.2,
            label="beta = %g" % beta)
ax.set(xlabel="GRPO step", ylabel="KL to the reference per answer (smoothed)", title="How far the policy moves")
ax.legend(fontsize=7)

ax = axes[0, 2]
ax.plot(kl_end, carry_right, "o-", color=labplot.PALETTE[0])
offsets = {0.0: (0, 9, "center"), 0.02: (-4, -15, "right"), 0.5: (6, -12, "left"), 2.0: (6, -12, "left")}
for beta, x, y in zip(betas, kl_end, carry_right):
    dx, dy, ha = offsets[beta]
    ax.annotate("beta = %g" % beta, (x, y), textcoords="offset points", xytext=(dx, dy), fontsize=8, ha=ha)
ax.axhline(sampled0[carry].mean(), color="0.3", ls=":", label="pretrained")
ax.set(xlabel="KL per answer at the end", ylabel="sampled answers right, carry problems",
       title="The penalty trades reward for closeness", ylim=(0.3, 1.02))
ax.legend(fontsize=7, loc="lower right")

ax = axes[1, 0]
for j, (name, v) in enumerate(curves.items()):
    ax.plot(ks, v, color=labplot.PALETTE[j], ls=labplot.LINES[j], marker="os^"[j], ms=4, label=name)
ax.set(xlabel="k (answers sampled per problem)", ylabel="pass@k on the test problems", xscale="log",
       xticks=[1, 2, 4, 8, 16], xticklabels=["1", "2", "4", "8", "16"], title="pass@1 rises a lot; pass@16 a little")
ax.legend(fontsize=7, loc="lower right")

ax = axes[1, 1]
cand = [s - 10, s, s + 10]
w = 0.38
ax.bar(np.arange(3) - w / 2, p0[cand], w, color="0.65", edgecolor="k", label="pretrained")
ax.bar(np.arange(3) + w / 2, p_exact[cand], w, color="0.25", edgecolor="k", hatch="//",
       label="after GRPO (exact)")
ax.set(xticks=range(3), xticklabels=["%d\n(carry forgotten)" % (s - 10), "%d\n(right)" % s, "%d" % (s + 10)],
       ylabel="probability of the whole answer", title="The answers to %02d+%02d=" % ex, ylim=(0, 1.05))
ax.legend(fontsize=7)

ax = axes[1, 2]
groups = [("pretrained", c0), ("exact verifier", c_exact), ("last-digit verifier", c_ld)]
for j, (name, c) in enumerate(groups):
    v = [(c[carry] / 16).mean(), (c[~carry] / 16).mean()]
    ax.bar(np.arange(2) + (j - 1) * 0.27, v, 0.27, color=["0.75", "0.35", "0.55"][j], edgecolor="k",
           hatch=["", "//", ".."][j], label=name)
ax.set(xticks=range(2), xticklabels=["with a carry", "without"], ylabel="sampled answers right",
       title="Where the gain is", ylim=(0, 1.22))
ax.legend(fontsize=7, loc="upper center", ncol=3)
labplot.save(fig, "lab15_rlvr")
