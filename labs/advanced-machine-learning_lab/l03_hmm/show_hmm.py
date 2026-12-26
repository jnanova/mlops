"""show_hmm.py (Lab 3): 300 packets: the reports, the true state, the posterior of drifting and the Viterbi path;
Baum-Welch on 5,000 packets."""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import hmm  # noqa: E402
import labplot  # noqa: E402
import mlhelp  # noqa: E402

labplot.setup()
pi, A, B = mlhelp.LINE_START, mlhelp.LINE_TRANS, mlhelp.LINE_EMIT
s, o = mlhelp.packing_line(300, seed=0)
alpha, c, ll = hmm.forward(o, pi, A, B)
g = hmm.posteriors(o, pi, A, B)
path = hmm.viterbi(o, pi, A, B)
naive = (o != 1).astype(int)
print("300 packets: %d drifting; reports under/on/over: %s" % (s.sum(), np.bincount(o, minlength=3)))
print("log p(reports) = %.2f" % ll)
print("state found: each packet alone %.3f; filtering %.3f; forward-backward %.3f; Viterbi %.3f" % (
    np.mean(naive == s), np.mean(alpha.argmax(axis=1) == s), np.mean(g.argmax(axis=1) == s), np.mean(path == s)))
print("changes of state: truth %d, each packet alone %d, Viterbi %d" % (
    np.sum(np.diff(s) != 0), np.sum(np.diff(naive) != 0), np.sum(np.diff(path) != 0)))
for n in (6, 10, 14):
    t0 = time.perf_counter()
    bf = hmm.brute_force_likelihood(o[:n], pi, A, B)
    t1 = time.perf_counter()
    fw = np.exp(hmm.forward(o[:n], pi, A, B)[2])
    t2 = time.perf_counter()
    print("n = %2d: brute force %.6e (%6.1f ms, %5d paths); forward %.6e (%.2f ms)" % (
        n, bf, 1000 * (t1 - t0), 2 ** n, fw, 1000 * (t2 - t1)))

fig, axs = plt.subplots(3, 1, figsize=(11.0, 5.4), sharex=True)
t = np.arange(300)
axs[0].scatter(t, o, s=6, c=np.array(["#D55E00", "#009E73", "#E69F00"])[o])
axs[0].set_yticks([0, 1, 2], ["under", "on", "over"])
axs[0].set_title("what the weigher reports")
axs[1].fill_between(t, 0, s, step="mid", color="#cccccc", label="truth: drifting")
axs[1].plot(t, g[:, 1], color=labplot.PALETTE[0], lw=1.2, label="p(drifting | all reports)")
axs[1].plot(t, alpha[:, 1], color=labplot.PALETTE[1], lw=0.9, ls="--", label="p(drifting | reports so far)")
axs[1].set_ylabel("probability")
axs[1].legend(fontsize=7, loc="center left", bbox_to_anchor=(1.01, 0.5))
axs[1].set_title("forward and forward-backward")
axs[2].fill_between(t, 0, s, step="mid", color="#cccccc", label="truth")
axs[2].step(t, path, where="mid", color=labplot.PALETTE[3], lw=1.2, label="Viterbi path")
axs[2].set_yticks([0, 1], ["normal", "drifting"])
axs[2].set_xlabel("packet")
axs[2].legend(fontsize=7, loc="center left", bbox_to_anchor=(1.01, 0.5))
axs[2].set_title("the single best path")
print(labplot.save(fig, "lab03_packing_line"))

s2, o2 = mlhelp.packing_line(5000, seed=1)
pi2, A2, B2, h = hmm.baum_welch(o2, [0.5, 0.5], [[0.8, 0.2], [0.2, 0.8]], [[0.2, 0.6, 0.2], [0.3, 0.4, 0.3]], 100)
np.set_printoptions(precision=3, suppress=True)
print("Baum-Welch on 5,000 reports, 100 rounds: log-likelihood %.1f -> %.1f" % (h[0], h[-1]))
print("A estimated:\n%s\nA true:\n%s" % (A2, A))
print("B estimated:\n%s\nB true:\n%s" % (B2, B))
