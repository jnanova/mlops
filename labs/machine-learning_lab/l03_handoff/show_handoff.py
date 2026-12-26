"""show_handoff.py (Lab 3): the energy model's coefficients, its residual plots, and the test set opened once."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import labdata  # noqa: E402
import labplot  # noqa: E402
import handoff as H  # noqa: E402

labplot.setup()
p = labdata.load_release()
train, test = labdata.split(p)
print("training products %d, test products %d (locked)" % (len(train), len(test)))
lm, hm = H.energy_model(train), H.robust_model(train)
print("least squares: intercept %.2f, coefficients %s" % (lm.intercept_, np.round(lm.coef_, 3)))
print("Huber:         intercept %.2f, coefficients %s" % (hm.intercept_, np.round(hm.coef_, 3)))
r = H.residuals(lm, train)
print(H.worst(train, r, 8).to_string(index=False))
fit = lm.predict(train[H.MACROS])
flag = train["energy_mismatch"].to_numpy()
fig, axs = plt.subplots(1, 2, figsize=(9.6, 3.6))
ax = axs[0]
ax.scatter(fit[~flag], r[~flag], s=4, alpha=0.3, color=labplot.PALETTE[0], label="label consistent")
ax.scatter(fit[flag], r[flag], s=8, alpha=0.7, color=labplot.PALETTE[3], label="flagged energy_mismatch")
ax.axhline(0, color="black", lw=0.8)
ax.set_xlabel("fitted energy (kcal per 100 g)")
ax.set_ylabel("residual (kcal)")
ax.set_title("residuals against fitted values")
ax.legend(fontsize=8, markerscale=2)
ax = axs[1]
ax.hist(r.clip(-150, 150), bins=np.arange(-150, 152, 5), color=labplot.PALETTE[0])
ax.set_yscale("log")
ax.set_xlabel("residual (kcal), clipped at 150")
ax.set_ylabel("products (log scale)")
ax.set_title("most residuals are tiny; a few are huge")
print(labplot.save(fig, "lab03_residuals"))
print("test set, opened once:", {k: round(v, 3) for k, v in H.test_once(hm, test).items()})
