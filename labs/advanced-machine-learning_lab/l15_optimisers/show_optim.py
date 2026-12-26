"""show_optim.py (Lab 15): four optimisers on the valley; the network of Lab 13 trained with each; a network against
boosted trees on NOVA 4."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from sklearn.preprocessing import StandardScaler  # noqa: E402

import labdata  # noqa: E402
import labplot  # noqa: E402
import optim as O  # noqa: E402

labplot.setup()
opts = [("SGD, lr 2/26", lambda: O.SGD(2 / 26)), ("momentum, lr 1/9, beta 4/9", lambda: O.Momentum(4 / 36, 4 / 9)),
        ("RMSProp, lr 0.05", lambda: O.RMSProp(0.05)), ("Adam, lr 0.5", lambda: O.Adam(0.5))]
fig, axs = plt.subplots(1, 2, figsize=(10.0, 3.6))
g0, g1 = np.meshgrid(np.linspace(-9, 2, 200), np.linspace(-1.5, 1.5, 120))
axs[0].contour(g0, g1, 0.5 * (g0 ** 2 + 25 * g1 ** 2), levels=np.geomspace(0.05, 60, 12), colors="#bbbbbb", linewidths=0.6)
for (name, make), colour in zip(opts, labplot.PALETTE):
    path = O.run(make(), (-8.0, 1.0), 60)
    axs[0].plot(path[:, 0], path[:, 1], marker=".", ms=3, lw=0.9, color=colour, label=name)
    n = O.steps_to_reach(make())
    print("%-28s steps to within 0.001 of the bottom: %s" % (name, n if n < 5000 else "never (5,000 tried)"))
    dist = np.linalg.norm(O.run(make(), (-8.0, 1.0), 300), axis=1)
    axs[1].semilogy(dist + 1e-16, color=colour, label=name)
axs[0].set_xlabel("w1")
axs[0].set_ylabel("w2")
axs[0].set_title("the first 60 steps on the valley")
axs[0].legend(fontsize=7, loc="lower right")
axs[1].set_xlabel("step")
axs[1].set_ylabel("distance to the bottom (log scale)")
axs[1].set_title("how fast they get there")
print(labplot.save(fig, "lab15_valley"))

p = labdata.load_release()
Xa, ya, Xv, yv = O.frames_nova(p)
s = StandardScaler().fit(np.log1p(Xa))
A = s.transform(np.log1p(Xa))
fig, ax = plt.subplots(figsize=(6.4, 3.6))
for (name, o), colour in zip([("SGD, lr 0.1", O.SGD(0.1)), ("momentum, lr 0.1, beta 0.9", O.Momentum(0.1, 0.9)),
                              ("RMSProp, lr 0.001", O.RMSProp(0.001)), ("Adam, lr 0.001", O.Adam(0.001))], labplot.PALETTE):
    h = O.train(o, A, ya, epochs=30)
    ax.plot(range(1, 31), h, color=colour, label=name)
    print("%-28s loss after 1, 10 and 30 epochs: %.3f %.3f %.3f" % (name, h[0], h[9], h[29]))
ax.set_xlabel("epoch")
ax.set_ylabel("training loss")
ax.set_title("the network of Lab 13, NOVA 4")
ax.legend(fontsize=8)
print(labplot.save(fig, "lab15_network_optimisers"))
print(O.final_table(Xa, ya, Xv, yv).round(3).to_string())
