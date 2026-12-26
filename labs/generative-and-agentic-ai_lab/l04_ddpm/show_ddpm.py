"""show_ddpm.py (Lab 4): the two noise schedules and what they do to an image; a DDPM for points in the plane,
watched as it samples; and a small DDPM trained on Fashion-MNIST for a few minutes, beside the course's model.
Prints the numbers and saves the charts in out/."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import torch  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

import gen  # noqa: E402
import labplot  # noqa: E402
import ddpm as D  # noqa: E402

gen.seed(4)
gen.threads()
labplot.setup()
T = 1000
lin, cos = D.Schedule(D.linear_schedule(T)), D.Schedule(D.cosine_schedule(T))
for name, s in (("linear", lin), ("cosine", cos)):
    snr = s.abar / (1 - s.abar)
    print("%s schedule: abar at t = 250, 500, 750, 1000: %s; log10 SNR from %.1f to %.1f" % (
        name, ", ".join("%.4f" % s.abar[k - 1].item() for k in (250, 500, 750, 1000)),
        math.log10(snr[0].item()), math.log10(snr[-1].item())))
fig, ax = plt.subplots(1, 2, figsize=(8.6, 3.0))
ts = np.arange(1, T + 1)
for j, (name, s) in enumerate((("linear", lin), ("cosine", cos))):
    ax[0].plot(ts, s.abar.numpy(), color=labplot.PALETTE[j], ls=labplot.LINES[j], label=name)
    ax[1].plot(ts, np.log10((s.abar / (1 - s.abar)).numpy()), color=labplot.PALETTE[j], ls=labplot.LINES[j],
               label=name)
ax[0].set(xlabel="t", ylabel="abar_t", title="Signal kept: abar_t")
ax[1].set(xlabel="t", ylabel="log10 SNR", title="Signal-to-noise ratio")
for a in ax:
    a.legend()
labplot.save(fig, "lab04_schedules")

xte, yte = gen.fashion("test")
x0 = gen.to_unit(xte[:1])
g = torch.Generator().manual_seed(40)
eps = torch.randn(1, 1, 28, 28, generator=g)
steps = [0, 50, 100, 250, 500, 750, 999]
strip = [gen.from_unit(D.q_sample(x0, torch.tensor([t]), eps, s))[0] for s in (lin, cos) for t in steps]
fig, ax = plt.subplots(figsize=(7.6, 2.6))
ax.imshow(gen.grid(np.stack(strip), 2), cmap="gray_r")
ax.set_axis_off()
ax.set_title("x_t for t = %s: linear (top) and cosine (bottom)" % ", ".join(str(t + 1) for t in steps))
labplot.save(fig, "lab04_forward")

# ---------------------------------------------------------------- points in the plane
data = torch.from_numpy(gen.toy2d("spiral", 20000, seed=41))
gen.seed(42)
net = D.TimeMLP(2)
opt = torch.optim.Adam(net.parameters(), lr=1e-3)
g = torch.Generator().manual_seed(43)
losses = []
with gen.Timer() as tm:
    for step in range(1, 6001):
        loss = D.ddpm_loss(net, data[torch.randint(len(data), (512,), generator=g)], lin, g)
        opt.zero_grad()
        loss.backward()
        opt.step()
        losses.append(loss.item())
with gen.Timer() as ts_:
    out, kept = D.sample(net, 3000, (2,), lin, torch.Generator().manual_seed(44), keep=(999, 600, 300, 100, 0))
ref = gen.toy2d("spiral", 3000, seed=45)
print("spiral: 6,000 steps of 512 points (%.0f s), loss %.3f (mean of the last 500); 3,000 samples in %.1f s"
      % (tm.seconds, np.mean(losses[-500:]), ts_.seconds))
print("  mean distance of a sample to the nearest training point %.3f; of a fresh data point %.3f"
      % (np.mean([np.min(np.linalg.norm(data.numpy()[:5000] - p, axis=1)) for p in out.numpy()[:500]]),
         np.mean([np.min(np.linalg.norm(data.numpy()[:5000] - p, axis=1)) for p in ref[:500]])))
fig, ax = plt.subplots(1, 5, figsize=(11, 2.5), sharex=True, sharey=True)
for a, t in zip(ax, (999, 600, 300, 100, 0)):
    a.scatter(*kept[t].numpy().T, s=1, color=labplot.PALETTE[0])
    a.set_title("x at t = %d" % t if t else "x_0 (samples)", fontsize=9)
    a.set_xlim(-3.2, 3.2)
    a.set_ylim(-3.2, 3.2)
    a.set_aspect("equal")
labplot.save(fig, "lab04_spiral")

# ---------------------------------------------------------------- a small DDPM on Fashion-MNIST
xtr, _ = gen.fashion("train")
X = gen.to_unit(xtr)
gen.seed(46)
unet = gen.UNet(ch=(32, 64, 64), classes=0)
opt = torch.optim.Adam(unet.parameters(), lr=2e-3)
g = torch.Generator().manual_seed(47)
curve = []
with gen.Timer() as tm:
    for step in range(1, 1201):
        loss = D.ddpm_loss(unet, X[torch.randint(len(X), (64,), generator=g)], cos, g)
        opt.zero_grad()
        loss.backward()
        opt.step()
        curve.append(loss.item())
print("Fashion-MNIST DDPM: U-Net of %d parameters, 1,200 steps of 64 images (%.0f s), loss %.3f (last 100)"
      % (sum(p.numel() for p in unet.parameters()), tm.seconds, np.mean(curve[-100:])))
unet.eval()
with gen.Timer() as tm:
    imgs, _ = D.sample(unet, 32, (1, 28, 28), cos, torch.Generator().manual_seed(48), clip=1.0)
print("  32 samples with 1,000 steps each in %.0f s" % tm.seconds)
flow = gen.load_flow()
gg = torch.Generator().manual_seed(49)
xc = torch.randn(32, 1, 28, 28, generator=gg)
tg = torch.linspace(1, 0, 21)
with torch.no_grad():
    for i in range(20):
        xc = xc + (tg[i + 1] - tg[i]) * flow(xc, tg[i].repeat(32), None)
fig, ax = plt.subplots(1, 2, figsize=(9.4, 2.9))
ax[0].imshow(gen.grid(gen.from_unit(imgs), 4), cmap="gray_r")
ax[0].set_title("Lab DDPM: 1,200 steps of training")
ax[1].imshow(gen.grid(gen.from_unit(xc), 4), cmap="gray_r")
ax[1].set_title("Course model: 4,000 steps, no class")
for a in ax:
    a.set_axis_off()
labplot.save(fig, "lab04_fashion")
fig, ax = plt.subplots(figsize=(5.0, 2.8))
w = 50
ax.plot(np.arange(w, len(curve) + 1), np.convolve(curve, np.ones(w) / w, mode="valid"), color=labplot.PALETTE[0])
ax.set(xlabel="step", ylabel="loss (mean of 50 steps)", title="Noise-prediction loss on Fashion-MNIST")
labplot.save(fig, "lab04_loss")
