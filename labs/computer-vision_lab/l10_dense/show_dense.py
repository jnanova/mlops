"""show_dense.py (Lab 10): the checkerboard that a transposed convolution leaves when its kernel does not divide
evenly by its stride, against resizing then convolving; and the measures of segmentation on a toy prediction."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402

import cv  # noqa: E402
import dense as D  # noqa: E402
import labplot  # noqa: E402

labplot.setup()

# 1. The checkerboard
x = torch.ones(1, 1, 8, 8)
outs = {"kernel 3, stride 2": D.transposed_conv(x, torch.ones(1, 1, 3, 3), 2, 1),
        "kernel 4, stride 2": D.transposed_conv(x, torch.ones(1, 1, 4, 4), 2, 1),
        "resize, then 3 x 3 conv": F.conv2d(F.interpolate(x, scale_factor=2, mode="nearest"), torch.ones(1, 1, 3, 3),
                                            padding=1)}
print("a flat 8 x 8 map of ones made about twice as large by three layers with all weights 1; the values inside "
      "(away from the border):")
for k, v in outs.items():
    inner = v[0, 0, 2:-2, 2:-2]
    print("  %-24s %s" % (k, sorted(set(inner.flatten().tolist()))))
fig, axs = plt.subplots(1, 3, figsize=(7.2, 2.6))
for ax, (k, v) in zip(axs, outs.items()):
    ax.imshow(v[0, 0].numpy(), cmap="gray", interpolation="nearest")
    ax.set_title(k, fontsize=9)
    ax.axis("off")
print(labplot.save(fig, "lab10_checkerboard"))

# 2. The measures on a toy prediction: the true mask moved by a few pixels
name = "samoyed_102"
m = cv.read_mask(name)
print("\n%s: %d pet pixels, %d background, %d border (ignored)" % (name, (m == 1).sum(), (m == 0).sum(),
                                                                    (m == 255).sum()))
print("predicting the pet mask moved right by d pixels (border pixels count as pet in the prediction):")
print("   d   pixel acc   IoU bg   IoU pet   mIoU    Dice pet")
for d in (0, 2, 5, 10, 20):
    pred = ((m == 1) | (m == 255)).long().roll(d, dims=1)
    if d:
        pred[:, :d] = 0
    r = D.seg_metrics(D.confusion(pred, m, 2))
    print("  %2d     %.3f     %.3f     %.3f    %.3f    %.3f" % (d, r["acc"], *r["iou"].tolist(), r["miou"],
                                                               r["dice"][1]))
