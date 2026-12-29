"""show_blocks.py (Lab 5): what a standard, a depthwise-separable and an inverted-residual layer cost (parameters,
multiply-adds, time on this computer); two whole networks of the course and two of torchvision, counted the same
way; and what mixup and CutMix do to a batch of pet images."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import torch  # noqa: E402
import torchvision  # noqa: E402
from torch import nn  # noqa: E402

import blocks as B  # noqa: E402
import cv  # noqa: E402
import labplot  # noqa: E402
import pets_given as P  # noqa: E402
import recipes as R  # noqa: E402

labplot.setup()
torch.set_num_threads(min(4, torch.get_num_threads()))
cv.seed(5)


def nparams(m):
    return sum(p.numel() for p in m.parameters())


# 1. One layer, three ways: 64 channels in and out, 28 x 28 maps
c, hw = 64, 28
x = torch.randn(32, c, hw, hw)
layers = {"standard 3 x 3": nn.Sequential(nn.Conv2d(c, c, 3, 1, 1, bias=False), nn.BatchNorm2d(c), nn.ReLU()),
          "depthwise-separable": B.separable(c, c),
          "inverted residual, t = 4": B.InvertedResidual(c, c, 1, 4),
          "the same with SE": B.InvertedResidual(c, c, 1, 4, se=True)}
hand = {"standard 3 x 3": B.conv_cost(c, c, 3, 1, hw, hw)[1],
        "depthwise-separable": B.conv_cost(c, c, 3, c, hw, hw)[1] + B.conv_cost(c, c, 1, 1, hw, hw)[1]}
print("one layer, %d channels in and out, %d x %d maps; time for a batch of 32 on this computer (%s, %d threads)"
      % (c, hw, hw, cv.device(), torch.get_num_threads()))
print("  %-26s %10s %14s %14s %10s" % ("layer", "parameters", "MACs by hand", "MACs counted", "ms"))
base = None
for nm, m in layers.items():
    macs = B.count_macs(m.eval(), x[:1])
    ms = B.latency(m, x)
    base = base or (macs, ms)
    print("  %-26s %10d %14s %14d %10.1f   (%.2f of the MACs and %.2f of the time of the standard layer)"
          % (nm, nparams(m), hand.get(nm, "-"), macs, ms, macs / base[0], ms / base[1]))


# 2. Whole networks
def mobile_s(num_classes=37):
    """A small MobileNet-like network from the blocks of this lab (widths as in MobileNetV3, fewer blocks)."""
    IR = B.InvertedResidual
    return nn.Sequential(
        nn.Conv2d(3, 16, 3, 2, 1, bias=False), nn.BatchNorm2d(16), nn.ReLU6(inplace=True),
        IR(16, 16, 1, 1), IR(16, 24, 2, 4), IR(24, 24, 1, 4), IR(24, 40, 2, 4, True), IR(40, 40, 1, 4, True),
        IR(40, 80, 2, 4), IR(80, 80, 1, 4), IR(80, 112, 1, 4, True), IR(112, 160, 1, 4, True),
        nn.Conv2d(160, 512, 1, bias=False), nn.BatchNorm2d(512), nn.ReLU6(inplace=True),
        nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Linear(512, num_classes))


print("\nwhole networks (random weights: only the sizes and the times matter here); one image for the MACs, a batch "
      "of 16 for the time")
nets = [("ResNetS (the course network)", cv.ResNetS(37), 112), ("mobile_s (blocks of this lab)", mobile_s(37), 112),
        ("torchvision resnet18", torchvision.models.resnet18(), 224),
        ("torchvision mobilenet_v3_small", torchvision.models.mobilenet_v3_small(), 224)]
print("  %-32s %5s %12s %12s %10s" % ("network", "input", "parameters", "MACs", "ms / 16"))
for nm, m, size in nets:
    m.eval()
    xx = torch.randn(16, 3, size, size)
    print("  %-32s %5d %12d %12d %10.1f" % (nm, size, nparams(m), B.count_macs(m, xx[:1]), B.latency(m, xx, 10, 2)))

# 3. Mixup and CutMix on four pet images
names = ["Abyssinian_10", "samoyed_102", "Russian_Blue_10", "beagle_10"]
xb = torch.stack([P.eval_crop(cv.read_image(n), 96) for n in names])
yb = torch.arange(4)
cv.seed(1)
rows = [("original", (xb, yb, yb, 1.0))]
cv.seed(1)
rows.append(("mixup", R.mixup(xb, yb, 0.4)))
cv.seed(3)
rows.append(("CutMix", R.cutmix(xb, yb, 1.0)))
fig, axs = plt.subplots(3, 4, figsize=(7.2, 5.6))
for r, (nm, (xm, ya, yb2, lam)) in enumerate(rows):
    for k in range(4):
        axs[r, k].imshow(xm[k].permute(1, 2, 0).clamp(0, 1).numpy())
        if nm == "original":
            axs[r, k].set_title(names[k].rsplit("_", 1)[0].replace("_", " "), fontsize=8)
        else:
            axs[r, k].set_title("%s: %.2f %s\n+ %.2f %s" % (nm, lam, "ASRB"[ya[k]], 1 - lam, "ASRB"[yb2[k]])
                                if ya[k] != yb2[k] else "%s: paired with itself" % nm, fontsize=8)
        axs[r, k].axis("off")
print("\nmixup lam %.2f, CutMix lam %.2f (the share of each label that the loss uses)" % (rows[1][1][3], rows[2][1][3]))
print(labplot.save(fig, "lab05_mixing"))
