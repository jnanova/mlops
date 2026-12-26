"""show_latent.py (Lab 8): the autoencoder's reconstructions and the floor they set; a flow model trained on
latents and compared with the course's pixel-space model; inpainting, SDEdit and inversion with the pixel-space
model. Prints the numbers and saves the charts in out/."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import torch  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

import gen  # noqa: E402
import labplot  # noqa: E402
import latent as L  # noqa: E402

gen.seed(8)
gen.threads()
labplot.setup()
ae = gen.load_autoencoder()
flow = gen.load_flow()
clf = gen.load_classifier()
xtr, ytr = gen.fashion("train")
xte, yte = gen.fashion("test")
ref = gen.features(xte, clf)


def acc(imgs, y):
    with torch.no_grad():
        return (clf(gen.to_unit(imgs)).argmax(1) == y).float().mean().item()


# 1. the autoencoder
N = 2000
with torch.no_grad():
    rec = gen.from_unit(ae(gen.to_unit(xte[:N])))
err = np.abs(rec.astype(np.float64) - xte[:N].astype(np.float64)).mean() / 255
print("autoencoder: 784 pixels -> %d latent numbers; mean absolute error %.3f of the range" % (4 * 7 * 7, err))
print("FD of %d test images: originals %.1f, reconstructions %.1f" % (
    N, gen.fd(xte[:N], ref, clf), gen.fd(rec, ref, clf)))
fig, ax = plt.subplots(2, 1, figsize=(8, 2.2))
for a, im, lab in zip(ax, (xte[:12], rec[:12]), ("test images", "after encoding and decoding")):
    a.imshow(gen.grid(im, 1), cmap="gray_r")
    a.set_axis_off()
    a.set_title(lab, fontsize=9)
labplot.save(fig, "lab08_recon")

# 2. a flow model of the latents
with gen.Timer() as tm:
    z = L.encode_all(ae, xtr)
print("encoded %d training images in %.1f s; latent mean %.3f, standard deviation %.3f" % (
    len(z), tm.seconds, z.mean().item(), z.std().item()))
gen.seed(80)
net = L.latent_net()
print("latent U-Net: %d parameters (the pixel-space model: %d)" % (
    sum(p.numel() for p in net.parameters()), sum(p.numel() for p in flow.parameters())))
with gen.Timer() as tm:
    log = L.train_latent(net, z, torch.as_tensor(ytr), steps=2000, gen=torch.Generator().manual_seed(81))
print("trained 2000 steps in %.0f s; loss %.3f -> %.3f" % (tm.seconds, log[0][1], log[-1][1]))
y = torch.arange(1000) % 10
rows = []
for name in ("latent", "pixel"):
    with gen.Timer() as tm:
        if name == "latent":
            x = L.sample_latent(net, ae, y, steps=16, gen=torch.Generator().manual_seed(82), w=2.0)
        else:
            x = L.generate_from(flow, torch.randn(1000, 1, 28, 28, generator=torch.Generator().manual_seed(82)),
                                y, steps=16, w=2.0)
    imgs = gen.from_unit(x)
    rows.append((name, gen.fd(imgs, ref, clf), acc(imgs, y), tm.seconds))
    print("%-6s model, 1000 samples, 16 steps, w = 2: FD %.1f, class accuracy %.3f, %.1f s" % rows[-1])
    if name == "latent":
        lat_imgs = imgs
fig, ax = plt.subplots(1, 2, figsize=(9.5, 3.2), gridspec_kw={"width_ratios": [1, 1.6]})
ax[0].plot([s for s, _ in log], [v for _, v in log], color=labplot.PALETTE[0])
ax[0].set(xlabel="step", ylabel="loss", title="Training on latents")
ax[1].imshow(gen.grid(lat_imgs[:40], 4), cmap="gray_r")
ax[1].set_axis_off()
ax[1].set_title("Decoded latent samples (w = 2)")
labplot.save(fig, "lab08_latent")

# 3. inpainting with the pixel-space model
x = gen.to_unit(xte[:6])
yy = torch.as_tensor(yte[:6])
keep = torch.ones(1, 1, 28, 28)
keep[..., 14:, :] = 0
outs = [L.inpaint(flow, x, keep, yy, steps=32, gen=torch.Generator().manual_seed(83 + k)) for k in range(3)]
print("inpainting the lower half: kept pixels unchanged:", bool(torch.allclose(outs[0][..., :14, :], x[..., :14, :])))
fig, ax = plt.subplots(5, 1, figsize=(5.6, 5.4))
rows_img = [xte[:6], gen.from_unit(x * keep + (1 - keep) * 0)] + [gen.from_unit(o) for o in outs]
labels = ["test images", "lower half removed", "filled in (seed 1)", "filled in (seed 2)", "filled in (seed 3)"]
for a, im, lab in zip(ax, rows_img, labels):
    a.imshow(gen.grid(im, 1), cmap="gray_r")
    a.set_axis_off()
    a.set_title(lab, fontsize=9)
labplot.save(fig, "lab08_inpaint")

# 4. SDEdit: pullovers made into coats
idx = np.where(yte == 2)[0][:200]
xp = gen.to_unit(xte[idx])
target = torch.full((200,), 4)
srows, strips = [], []
for s in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0):
    out = L.sdedit(flow, xp, target, s, steps=32, gen=torch.Generator().manual_seed(84))
    imgs = gen.from_unit(out)
    dist = (out - xp).abs().mean().item() / 2
    srows.append((s, dist, acc(imgs, target)))
    strips.append(imgs[:6])
    print("SDEdit strength %.1f: change %.3f of the range, classified as Coat %.3f" % srows[-1])
fig, ax = plt.subplots(1, 2, figsize=(10, 3.4), gridspec_kw={"width_ratios": [1, 1.25]})
ax[0].plot([r[0] for r in srows], [r[1] for r in srows], marker="o", color=labplot.PALETTE[0],
           label="change from the input")
ax[0].plot([r[0] for r in srows], [r[2] for r in srows], marker="s", color=labplot.PALETTE[1],
           label="share classified as Coat")
ax[0].set(xlabel="strength (time the input is noised to)", ylim=(-0.03, 1.03), title="Faithfulness and edit")
ax[0].legend()
ax[1].imshow(gen.grid(np.concatenate(strips), 6), cmap="gray_r")
ax[1].set_axis_off()
ax[1].set_title("Pullover to Coat: strength 0 (top) to 1 (bottom)", fontsize=9)
labplot.save(fig, "lab08_sdedit")

# 5. inversion: how exactly the ODE gives the image back, then editing by changing the class
xi = gen.to_unit(xte[:200])
yi = torch.as_tensor(yte[:200])
irows = []
for k in (4, 8, 16, 32, 64):
    zi = L.invert(flow, xi, yi, steps=k)
    back = L.generate_from(flow, zi, yi, steps=k)
    irows.append((k, (back - xi).abs().mean().item() / 2, zi.std().item()))
    print("inversion with %2d steps: error after regenerating %.4f of the range; noise standard deviation %.2f" % irows[-1])
sneak = np.where(yte == 7)[0][:6]
xs = gen.to_unit(xte[sneak])
zs = L.invert(flow, xs, torch.full((6,), 7), steps=64)
same = L.generate_from(flow, zs, torch.full((6,), 7), steps=64)
boot = L.generate_from(flow, zs, torch.full((6,), 9), steps=64)
sand = L.generate_from(flow, zs, torch.full((6,), 5), steps=64)
print("edit by inversion: Sneaker -> Ankle boot classified %.2f, -> Sandal %.2f" % (
    acc(gen.from_unit(boot), torch.full((6,), 9)), acc(gen.from_unit(sand), torch.full((6,), 5))))
fig, ax = plt.subplots(1, 2, figsize=(10, 3.2), gridspec_kw={"width_ratios": [1, 1.2]})
ax[0].plot([r[0] for r in irows], [r[1] for r in irows], marker="o", color=labplot.PALETTE[0])
ax[0].set(xscale="log", yscale="log", xlabel="Euler steps each way", ylabel="mean error (fraction of range)",
          title="Invert, then regenerate")
ax[0].set_xticks([4, 8, 16, 32, 64], ["4", "8", "16", "32", "64"])
ax[0].set_xticks([], minor=True)
ax[0].set_yticks([0.01, 0.02, 0.05, 0.1], ["0.01", "0.02", "0.05", "0.1"])
ax[0].set_yticks([], minor=True)
ax[1].imshow(gen.grid(gen.from_unit(torch.cat([xs, same, boot, sand])), 4), cmap="gray_r")
ax[1].set_axis_off()
ax[1].set_title("Sneakers; regenerated; as Ankle boot; as Sandal", fontsize=9)
labplot.save(fig, "lab08_invert")
