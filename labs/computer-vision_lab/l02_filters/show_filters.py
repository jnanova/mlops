"""show_filters.py (Lab 2): correlation and convolution; blurring and removing noise; separable filters and their
speed; edges by Sobel and by Canny; the first-layer filters that the course network learnt; aliasing and
smoothing before subsampling; a Gaussian pyramid."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402

import cv  # noqa: E402
import filters as Fi  # noqa: E402
import labplot  # noqa: E402

labplot.setup()
torch.set_num_threads(min(4, torch.get_num_threads()))


def grey(name):
    rgb = torch.from_numpy(cv.read_rgb(name)).double() / 255
    return rgb @ torch.tensor([0.299, 0.587, 0.114], dtype=torch.float64)


def psnr(a, b):
    return 10 * np.log10(1.0 / ((a - b) ** 2).mean().item())


# 1. Correlation and convolution
k = torch.tensor([[0.0, 0, 0], [0, 0, 1], [0, 0, 0]], dtype=torch.float64)
dot = torch.zeros(5, 5, dtype=torch.float64)
dot[2, 2] = 1.0
print("a single bright pixel, correlated with a kernel whose only 1 is right of centre:")
print(Fi.correlate(dot, k).int().numpy())
print("the same pixel convolved (the kernel turned half a turn first):")
print(Fi.correlate(dot, k.flip(0, 1)).int().numpy())

# 2. Blur and noise
cv.seed(2)
img = grey("Birman_100")
H, W = img.shape
noisy = (img + 0.08 * torch.randn(H, W, dtype=torch.float64)).clamp(0, 1)
salt = img.clone()
r = torch.rand(H, W)
salt[r < 0.05] = 0.0
salt[r > 0.95] = 1.0
box = torch.full((5, 5), 1 / 25, dtype=torch.float64)
rows = []
for nm_, x in (("Gaussian noise (std 0.08)", noisy), ("salt and pepper (10%)", salt)):
    pad = F.pad(x[None, None], (2, 2, 2, 2), mode="reflect")
    res = {"noisy": x, "box 5 x 5": F.conv2d(pad, box[None, None])[0, 0],
           "Gaussian sigma 1": Fi.gaussian_blur(x, 1.0), "median 3 x 3": Fi.median_filter(x, 3)}
    rows.append((nm_, res))
    print("\n%s: PSNR against the clean image (higher is better)" % nm_)
    for key, v in res.items():
        print("  %-18s %5.1f dB" % (key, psnr(v, img)))
fig, axs = plt.subplots(2, 4, figsize=(8.4, 4.2))
for i, (nm_, res) in enumerate(rows):
    for j, (key, v) in enumerate(res.items()):
        axs[i, j].imshow(v.numpy(), cmap="gray", vmin=0, vmax=1)
        axs[i, j].set_title("%s\n%.1f dB" % (key, psnr(v, img)), fontsize=8)
        axs[i, j].axis("off")
print(labplot.save(fig, "lab02_denoise"))

# 3. Separable filters are cheaper
big = torch.rand(512, 512, dtype=torch.float32)
for sigma in (1.0, 3.0, 6.0):
    g = Fi.gaussian_kernel1d(sigma, torch.float32)
    r = len(g) // 2
    pad = F.pad(big[None, None], (r, r, r, r), mode="reflect")
    k2 = torch.outer(g, g)[None, None]
    with cv.Timer() as t2:
        for _ in range(5):
            a = F.conv2d(pad, k2)
    with cv.Timer() as t1:
        for _ in range(5):
            b = Fi.gaussian_blur(big, sigma)
    print("sigma %.0f, kernel %2d x %-2d: 2-D pass %6.1f ms, two 1-D passes %5.1f ms; %4d against %3d multiplications "
          "a pixel; largest difference %.1e" % (sigma, len(g), len(g), 200 * t2.seconds, 200 * t1.seconds,
                                                 len(g) ** 2, 2 * len(g), (a[0, 0] - b).abs().max().item()))

# 4. Edges
name = "Abyssinian_10"
img = grey(name)
gx, gy = Fi.sobel(Fi.gaussian_blur(img, 1.0))
mag = torch.sqrt(gx ** 2 + gy ** 2)
thin = Fi.nonmax_suppress(gx, gy)
edges = Fi.canny(img, 1.0, 0.1, 0.25)
print("\n%s (%d x %d): Sobel magnitude above a tenth of its largest value at %d pixels; after thinning %d; Canny "
      "keeps %d (%.1f%% of the image)" % (name, img.shape[1], img.shape[0], (mag > 0.1 * mag.max()).sum(),
                                          (thin > 0.1 * thin.max()).sum(), edges.sum(), 100 * edges.float().mean()))
fig, axs = plt.subplots(1, 4, figsize=(8.6, 2.3))
ang = torch.atan2(gy, gx)
hsv = np.stack([(ang.numpy() + np.pi) / (2 * np.pi), np.ones(img.shape),
                (mag / mag.max()).clamp(0, 1).numpy() ** 0.5], -1)
import matplotlib.colors as mcolors  # noqa: E402
for ax, (im, title, cmap) in zip(axs, ((img, "grey", "gray"), (mag, "gradient magnitude", "gray"),
                                       (mcolors.hsv_to_rgb(hsv), "direction (hue)", None),
                                       (edges, "Canny", "gray"))):
    ax.imshow(im if not torch.is_tensor(im) else im.numpy(), cmap=cmap)
    ax.set_title(title, fontsize=9)
    ax.axis("off")
print(labplot.save(fig, "lab02_edges"))

# 5. What the first layer of the course network learnt
net = cv.load_model("resnet_s_nette20")
w = net.stem[0].weight.detach()                                  # (32, 3, 3, 3)
kx = torch.tensor(Fi.SOBEL_X)
gr = w.mean(1)                                                   # each filter's response to grey (mean of channels)
cos_x = (gr.view(32, -1) @ kx.reshape(-1)) / (gr.view(32, -1).norm(dim=1) * kx.norm())
cos_y = (gr.view(32, -1) @ kx.T.reshape(-1)) / (gr.view(32, -1).norm(dim=1) * kx.norm())
edge_like = torch.maximum(cos_x.abs(), cos_y.abs())
colour = (w - w.mean(1, keepdim=True)).flatten(1).norm(dim=1) / w.flatten(1).norm(dim=1)
print("\nthe 32 filters of the first layer (3 x 3 x 3): %d look like a Sobel filter (|cosine| > 0.7 with Sobel x or y, "
      "on their grey part); %d respond mostly to colour (over half their size in the differences between channels)"
      % ((edge_like > 0.7).sum(), (colour > 0.5).sum()))
order = torch.argsort(-edge_like)
fig, axs = plt.subplots(4, 8, figsize=(7.2, 3.8))
for ax, i in zip(axs.ravel(), order.tolist()):
    f = w[i]
    f = (f - f.min()) / (f.max() - f.min())
    ax.imshow(f.permute(1, 2, 0).numpy(), interpolation="nearest")
    ax.set_title("%.2f" % edge_like[i], fontsize=7)
    ax.axis("off")
print(labplot.save(fig, "lab02_learnt"))

# 6. Aliasing
n = 256
yy, xx = np.mgrid[0:n, 0:n] - n / 2
zone = torch.from_numpy(0.5 + 0.5 * np.cos(np.pi * (xx ** 2 + yy ** 2) / n))
naive = Fi.downsample(zone, 4, smooth=False)
smooth = Fi.downsample(zone, 4, smooth=True)
tv_bad = F.interpolate(zone[None, None], scale_factor=0.25, mode="bilinear", antialias=False)[0, 0]
tv_good = F.interpolate(zone[None, None], scale_factor=0.25, mode="bilinear", antialias=True)[0, 0]
print("\na zone plate (rings that get finer outwards), 256 -> 64 pixels: mean |value - 0.5| at the outer corners,"
      " where the rings are finer than the new pixels (0 would be a flat grey):")
for nm_, im in (("every 4th pixel", naive), ("blur, then every 4th", smooth), ("interpolate, antialias off", tv_bad),
                ("interpolate, antialias on", tv_good)):
    print("  %-28s %.3f" % (nm_, (im[:12, :12] - 0.5).abs().mean().item()))
fig, axs = plt.subplots(1, 4, figsize=(8.4, 2.4))
for ax, (im, title) in zip(axs, ((zone, "zone plate, 256 x 256"), (naive, "every 4th pixel"),
                                 (smooth, "blur, then every 4th"), (tv_good, "interpolate(antialias=True)"))):
    ax.imshow(im.numpy(), cmap="gray", vmin=0, vmax=1, interpolation="nearest")
    ax.set_title(title, fontsize=8)
    ax.axis("off")
print(labplot.save(fig, "lab02_aliasing"))

# 7. A Gaussian pyramid
pyr = Fi.pyramid(grey("Abyssinian_10"), 4)
print("\nthe pyramid of %s (width x height): %s" % (name, ", ".join("%d x %d" % (p.shape[1], p.shape[0]) for p in pyr)))
fig = plt.figure(figsize=(7.0, 2.6), layout="none")
widths = [p.shape[1] for p in pyr]
x0 = 0
for p in pyr:
    ax = fig.add_axes([x0 / sum(widths) * 0.98, 0.05 + 0.9 * (1 - p.shape[0] / pyr[0].shape[0]),
                       p.shape[1] / sum(widths) * 0.98, 0.9 * p.shape[0] / pyr[0].shape[0]])
    ax.imshow(p.numpy(), cmap="gray", vmin=0, vmax=1)
    ax.set_title("%d x %d" % (p.shape[1], p.shape[0]), fontsize=8)
    ax.axis("off")
    x0 += p.shape[1]
print(labplot.save(fig, "lab02_pyramid"))
