"""show_images.py (Lab 1): a pet photograph as numbers; three ways to make it grey; sRGB and linear light; hue,
saturation and value; equalising a dark image; the point operations of photometric augmentation; Otsu's threshold
against the true outline of the pet; and the channel statistics of the training images."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

import cv  # noqa: E402
import images as I  # noqa: E402
import labplot  # noqa: E402

labplot.setup()
train, val = cv.pets("train"), cv.pets("val")

# 1. An image as numbers
name = "Bengal_101"
img = cv.read_rgb(name)
t = cv.read_image(name)
print("%s: NumPy array %s of %s (height, width, channels); values %d to %d; %d bytes" % (
    name, img.shape, img.dtype, img.min(), img.max(), img.nbytes))
print("the same image as a PyTorch tensor: %s of %s (channels, height, width)" % (tuple(t.shape), t.dtype))
r, c = 60, 100
print("the pixel in row %d, column %d: R %d, G %d, B %d (x = %d, y = %d)" % (r, c, *img[r, c], c, r))
allp = cv.pets()
short, long_ = np.minimum(allp.width, allp.height), np.maximum(allp.width, allp.height)
sides = "%d" % short.min() if short.min() == short.max() else "%d to %d" % (short.min(), short.max())
print("all %d images: shorter side %s; longer side %d to %d; %d wider than tall, %d taller than wide, %d square"
      % (len(allp), sides, long_.min(), long_.max(), (allp.width > allp.height).sum(),
         (allp.width < allp.height).sum(), (allp.width == allp.height).sum()))

# 2. Grey three ways
y = I.luma(img)
pil = np.asarray(Image.fromarray(img).convert("L")).astype(int)
mean_grey = img.mean(axis=2)
print("\nluma against Pillow's grey: %.2f%% of pixels equal, largest difference %d" % (
    100 * (np.rint(y) == pil).mean(), np.abs(np.rint(y) - pil).max()))
for nm_, rgb in (("pure red", (255, 0, 0)), ("pure green", (0, 255, 0)), ("pure blue", (0, 0, 255))):
    print("  %-10s mean of channels %5.1f   luma %5.1f" % (nm_, np.mean(rgb), I.luma(np.array(rgb))))
fig, axs = plt.subplots(1, 3, figsize=(7.2, 2.3))
for ax, (im, title) in zip(axs, ((img, "colour"), (mean_grey, "mean of R, G, B"), (y, "luma (0.299, 0.587, 0.114)"))):
    ax.imshow(im if im.ndim == 3 else im, cmap=None if im.ndim == 3 else "gray", vmin=0, vmax=255)
    ax.set_title(title, fontsize=9)
    ax.axis("off")
print(labplot.save(fig, "lab01_grey"))

# 3. sRGB and linear light
print("\nhalf the light of white is sRGB %.3f (level %d), not 0.5; sRGB 0.5 (level 128) is %.1f%% of the light" % (
    I.linear_to_srgb(0.5), I.to_uint8(I.linear_to_srgb(0.5)), 100 * I.srgb_to_linear(128 / 255)))
a = I.to_float(img)
crop = a[:a.shape[0] // 4 * 4, :a.shape[1] // 4 * 4]
blk = lambda z: z.reshape(z.shape[0] // 4, 4, z.shape[1] // 4, 4, 3).mean(axis=(1, 3))  # noqa: E731
naive = blk(crop)
right = I.linear_to_srgb(blk(I.srgb_to_linear(crop)))
print("averaging 4 x 4 blocks: in sRGB numbers the result is darker than in linear light by %.3f on average "
      "(largest %.3f)" % ((right - naive).mean(), (right - naive).max()))
fig, ax = plt.subplots(figsize=(4.6, 3.2))
xs = np.linspace(0, 1, 256)
ax.plot(xs, I.srgb_to_linear(xs), label="sRGB value -> light")
ax.plot(xs, xs, ls="--", color="0.5", label="a straight line")
ax.scatter([0.5, I.linear_to_srgb(0.5)], [I.srgb_to_linear(0.5), 0.5], color=labplot.PALETTE[3], zorder=3)
ax.annotate("level 128: 21% of the light", (0.5, I.srgb_to_linear(0.5)), (0.03, 0.55), fontsize=8,
            arrowprops=dict(arrowstyle="->", lw=0.8))
ax.annotate("half the light: level 188", (I.linear_to_srgb(0.5), 0.5), (0.45, 0.85), fontsize=8,
            arrowprops=dict(arrowstyle="->", lw=0.8))
ax.set_xlabel("sRGB value in the file (0 to 1)")
ax.set_ylabel("light (linear)")
ax.legend(loc="upper left", fontsize=8)
print(labplot.save(fig, "lab01_gamma"))

# 4. Hue, saturation and value
name_c = "Abyssinian_10"
rgbc = cv.read_rgb(name_c)
hsv = I.rgb_to_hsv(I.to_float(rgbc))
fig, axs = plt.subplots(1, 4, figsize=(8.0, 2.1))
axs[0].imshow(rgbc)
axs[0].set_title("colour", fontsize=9)
for ax, k, title, cmap in zip(axs[1:], range(3), ("hue", "saturation", "value"), ("hsv", "gray", "gray")):
    ax.imshow(hsv[..., k], cmap=cmap, vmin=0, vmax=1)
    ax.set_title(title, fontsize=9)
for ax in axs:
    ax.axis("off")
print(labplot.save(fig, "lab01_hsv"))
flat = hsv.reshape(-1, 3)
coloured = (flat[:, 1] > 0.2) & (flat[:, 2] > 0.2)
counts = np.bincount((flat[coloured, 0] * 36).astype(int) % 36, minlength=36)
print("\n%s: %.0f%% of pixels have saturation and value above 0.2; their commonest hue is %d to %d degrees "
      "(red is 0, yellow 60)" % (name_c, 100 * coloured.mean(), 10 * counts.argmax(), 10 * counts.argmax() + 10))
print("hue is an angle: the hues 0.02 and 0.98 are both red, yet their plain average, 0.50, is cyan")

# 5. Equalising the darkest training image
means = np.array([I.luma(cv.read_rgb(n)).mean() for n in train.name])
dark = train.name[int(np.argmin(means))]
g = np.rint(I.luma(cv.read_rgb(dark))).astype(np.uint8)
e = I.equalise(g)
print("\nthe darkest of the %d training images, %s: mean level %.1f, levels %d to %d; after equalisation mean %.1f" % (
    len(train), dark, g.mean(), g.min(), g.max(), e.mean()))
print("training images with a mean level below 60: %d; above 190: %d" % ((means < 60).sum(), (means > 190).sum()))
fig, axs = plt.subplots(2, 2, figsize=(7.0, 4.6), gridspec_kw=dict(height_ratios=[1.3, 1]))
for k, (im, title) in enumerate(((g, "the darkest training image"), (e, "equalised"))):
    axs[0, k].imshow(im, cmap="gray", vmin=0, vmax=255)
    axs[0, k].set_title(title, fontsize=9)
    axs[0, k].axis("off")
    hh = I.histogram(im)
    axs[1, k].bar(np.arange(256), hh, width=1.0, color=labplot.PALETTE[0])
    ax2 = axs[1, k].twinx()
    ax2.plot(np.arange(256), I.cdf(hh), color=labplot.PALETTE[3])
    ax2.set_ylim(0, 1.02)
    ax2.grid(False)
    axs[1, k].set_xlabel("grey level")
    axs[1, k].set_xlim(0, 255)
    if k == 0:
        axs[1, k].set_ylabel("pixels")
    else:
        ax2.set_ylabel("running share (cdf)", color=labplot.PALETTE[3])
print(labplot.save(fig, "lab01_equalise"))

# 6. Point operations of photometric augmentation
a = I.to_float(cv.read_rgb("Russian_Blue_10"))
fig, axs = plt.subplots(1, 5, figsize=(8.4, 2.0))
for ax, (kw, title) in zip(axs, ((dict(), "original"), (dict(brightness=0.2), "brightness +0.2"),
                                 (dict(contrast=0.5), "contrast 0.5"), (dict(gamma=0.6), "gamma 0.6"),
                                 (dict(gamma=1.8), "gamma 1.8"))):
    ax.imshow(I.adjust(a, **kw))
    ax.set_title(title, fontsize=9)
    ax.axis("off")
print(labplot.save(fig, "lab01_adjust"))


# 7. Otsu's threshold against the trimap
def iou(pred, mask):
    keep = mask != cv.IGNORE
    p, m = pred[keep], mask[keep] == 1
    return (p & m).sum() / max((p | m).sum(), 1)


scores, kept = [], []
for n in val.name:
    m = cv.read_mask(n).numpy()
    if (m == 1).sum() == 0:
        continue
    gg = np.rint(I.luma(cv.read_rgb(n))).astype(np.uint8)
    th = I.otsu(gg)
    best = max(iou(gg >= th, m), iou(gg < th, m))       # the better side, chosen with the answer in hand
    scores.append(best)
    kept.append(n)
scores = np.array(scores)
order = np.argsort(-scores, kind="stable")                  # the best, two in the middle, the worst
picks = [kept[order[0]], kept[order[len(order) // 3]], kept[order[2 * len(order) // 3]], kept[order[-1]]]
shown = []
for n in picks:
    m = cv.read_mask(n).numpy()
    gg = np.rint(I.luma(cv.read_rgb(n))).astype(np.uint8)
    th = I.otsu(gg)
    shown.append((n, gg, th, m, max(iou(gg >= th, m), iou(gg < th, m))))
print("\nOtsu's threshold on %d validation images, the better side chosen with the true mask: mean IoU with the pet "
      "%.3f; IoU above 0.8 for %.1f%%, below 0.5 for %.1f%%" % (len(scores), scores.mean(), 100 * (scores > 0.8).mean(),
                                                              100 * (scores < 0.5).mean()))
fig, axs = plt.subplots(3, len(shown), figsize=(7.6, 5.4))
for j, (n, gg, th, m, best) in enumerate(shown):
    axs[0, j].imshow(cv.read_rgb(n))
    axs[0, j].set_title(val.set_index("name").breed[n], fontsize=9)
    side = (gg >= th) if iou(gg >= th, m) >= iou(gg < th, m) else (gg < th)
    axs[1, j].imshow(side, cmap="gray")
    axs[1, j].set_title("Otsu (t = %d), IoU %.2f" % (th, best), fontsize=8)
    shown_mask = np.where(m == cv.IGNORE, 0.5, m)
    axs[2, j].imshow(shown_mask, cmap="gray", vmin=0, vmax=1)
    axs[2, j].set_title("the true mask", fontsize=8)
for ax in axs.ravel():
    ax.axis("off")
print(labplot.save(fig, "lab01_otsu"))

# 8. The statistics that normalise a network's input
with cv.Timer() as tm:
    mean, std = I.channel_stats(cv.read_rgb(n) for n in train.name)
print("\nchannel statistics of the %d training images (%.1f s): mean R %.3f G %.3f B %.3f, std R %.3f G %.3f B %.3f"
      % (len(train), tm.seconds, *mean, *std))
print("those of ImageNet, used by the course network:      mean R %.3f G %.3f B %.3f, std R %.3f G %.3f B %.3f"
      % (*cv.MEAN, *cv.STD))
