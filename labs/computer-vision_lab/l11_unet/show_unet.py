"""show_unet.py (Lab 11): the receptive field of each stage of ResNetS, and what dilation does to it; the band round a
pet's outline on which Lab 11 measures the edges."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import cv  # noqa: E402
import labplot  # noqa: E402
import unet as U  # noqa: E402

labplot.setup()

# 1. Receptive fields of ResNetS: (kernel, stride, dilation) of every 3 x 3 convolution on the main path
stem = [(3, 2, 1), (3, 1, 1)]
stage = lambda s, d=1: [(3, s, d), (3, 1, d), (3, 1, d), (3, 1, d)]  # noqa: E731
layers = stem + stage(1) + stage(2) + stage(2) + stage(2)
print("receptive field of one output pixel of each stage of ResNetS (main path, 3 x 3 convolutions):")
for name, n in (("stem", 2), ("stage 1", 6), ("stage 2", 10), ("stage 3", 14), ("stage 4", 18)):
    r, j = U.receptive_field(layers[:n])
    print("  %-8s stride %2d, receptive field %3d x %3d pixels" % (name, j, r, r))
dil = stem + stage(1) + stage(2) + stage(2) + stage(1, 2)
r, j = U.receptive_field(dil)
print("stage 4 with stride 1 and dilation 2 instead (DeepLab's way to keep detail): stride %d, receptive field %d; "
      "its maps are 4 times as large (14 x 14 instead of 7 x 7 for a 112 x 112 image)" % (j, r))
print("(a 112 x 112 input: the receptive field of stage 4 is larger than the image, so every output pixel can see "
      "the whole pet; the skips of a U-Net bring back the detail that the strides threw away)")

# 2. The band round the outline
name = "samoyed_102"
m = cv.read_mask(name)
img = cv.read_rgb(name)
fig, axs = plt.subplots(1, 3, figsize=(7.8, 2.4))
axs[0].imshow(img)
axs[0].set_title(name, fontsize=9)
axs[1].imshow(np.where(m.numpy() == 255, 0.5, m.numpy()), cmap="gray")
axs[1].set_title("trimap: pet, border (grey), background", fontsize=9)
for ax, w in zip(axs[2:], (3,)):
    band = U.border_band(m, w)
    show = img.astype(float) / 255 * 0.35
    show[band.numpy()] = (0.84, 0.37, 0.0)
    ax.imshow(show)
    ax.set_title("band of width %d: %d pixels" % (w, band.sum()), fontsize=9)
for ax in axs:
    ax.axis("off")
print(labplot.save(fig, "lab11_band"))
