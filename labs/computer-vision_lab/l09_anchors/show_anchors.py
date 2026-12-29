"""show_anchors.py (Lab 9): anchors on a pet mosaic and the ones that become positive; how many positives a box gets
by its size; RoI Align against the older RoI pooling, which rounds; and DETR's matching against a greedy one."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402
import torchvision.ops as ops  # noqa: E402

import anchors as A  # noqa: E402
import boxes_given as B  # noqa: E402
import cv  # noqa: E402
import labplot  # noqa: E402
import mosaic_given as Mo  # noqa: E402

labplot.setup()


def draw(ax, b, colour, ls="-", lw=1.2):
    x0, y0, x1, y1 = [float(v) for v in b]
    ax.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, edgecolor=colour, ls=ls, lw=lw))


# 1. Anchors on a mosaic
SIZES, RATIOS, STRIDE, S = (32, 64, 128), (0.5, 1.0, 2.0), 16, 160
anc = A.make_anchors(S // STRIDE, S // STRIDE, STRIDE, SIZES, RATIOS)
d = Mo.make_mosaic("val", 2, 1, S)
labels, matched = A.label_anchors(anc, d["boxes"])
print("a %d x %d mosaic, stride %d: %d cells x %d shapes = %d anchors; for its %d pets: %d positive, %d ignored, %d "
      "negative" % (S, S, STRIDE, (S // STRIDE) ** 2, len(SIZES) * len(RATIOS), len(anc), len(d["boxes"]),
                    (labels == 1).sum(), (labels == -1).sum(), (labels == 0).sum()))
fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.6))
axs[0].imshow(d["image"].permute(1, 2, 0).numpy())
cell = 45                                                 # one cell: its nine anchors
for k in range(cell * 9, cell * 9 + 9):
    draw(axs[0], anc[k], "#E69F00", lw=1.0)
axs[0].set_title("the 9 anchors of one cell", fontsize=9)
axs[1].imshow(d["image"].permute(1, 2, 0).numpy())
for b in d["boxes"]:
    draw(axs[1], b, "white", lw=2.2)
for k in (labels == 1).nonzero().squeeze(1).tolist():
    draw(axs[1], anc[k], "#0072B2", ls="--", lw=1.0)
axs[1].set_title("pets (white) and their positive anchors", fontsize=9)
for ax in axs:
    ax.set_xlim(0, S)
    ax.set_ylim(S, 0)
    ax.axis("off")
print(labplot.save(fig, "lab09_anchors"))

# 2. Positives per box, by size
pos_n, sides, best = [], [], []
for k in range(300):
    d = Mo.make_mosaic("val", k, 1, S)
    labels, matched = A.label_anchors(anc, d["boxes"])
    iou = B.box_iou(anc, d["boxes"])
    for m, b in enumerate(d["boxes"]):
        pos_n.append(int(((labels == 1) & (matched == m)).sum()))
        sides.append(float(torch.sqrt((b[2] - b[0]) * (b[3] - b[1]))))
        best.append(float(iou[:, m].max()))
pos_n, sides, best = map(np.array, (pos_n, sides, best))
print("\n%d pets in 300 validation mosaics; positive anchors per pet, by the pet's size (square root of its box area):"
      % len(sides))
bins = [(0, 32), (32, 48), (48, 64), (64, 96), (96, 161)]
for lo, hi in bins:
    sel = (sides >= lo) & (sides < hi)
    print("  side %3d-%3d: %4d pets, %.1f positives each on average; %3.0f%% have no anchor of IoU 0.5 (only their best "
          "anchor, by the rescue rule)" % (lo, hi, sel.sum(), pos_n[sel].mean(), 100 * (best[sel] < 0.5).mean()))
fig, ax = plt.subplots(figsize=(5.4, 2.8))
ax.scatter(sides, pos_n + np.random.default_rng(0).uniform(-0.2, 0.2, len(sides)), s=5, alpha=0.4)
ax.set_xlabel("pet size in pixels (square root of the box area)")
ax.set_ylabel("positive anchors")
ax.set_title("Anchors of sizes 32, 64, 128 at stride 16")
print(labplot.save(fig, "lab09_positives"))

# 3. RoI Align against RoI pooling
row = cv.pets("val").query("heads == 1").iloc[3]
img = cv.read_image(row["name"]).double()[None] / 255
coarse = F.avg_pool2d(img, 8)                       # a "feature map" at stride 8
head = torch.tensor([[row.head_x0, row.head_y0, row.head_x1, row.head_y1]], dtype=torch.float64)
exact = ops.roi_align(img, [head], 7, 1.0, 4, aligned=True)       # the head sampled from the full image
pool = ops.roi_pool(coarse.float(), [head.float()], 7, 1 / 8).double()
align = ops.roi_align(coarse, [head], 7, 1 / 8, 2, aligned=True)
print("\nthe head of %s, %0.f x %.0f pixels, read from a map at stride 8 into 7 x 7 bins; mean difference from the "
      "head read off the full image: RoI pooling (rounds the box to the map's cells) %.3f; RoI Align %.3f"
      % (row["name"], head[0, 2] - head[0, 0], head[0, 3] - head[0, 1], (pool - exact).abs().mean(),
         (align - exact).abs().mean()))
fig, axs = plt.subplots(1, 4, figsize=(8.0, 2.2))
axs[0].imshow(img[0].permute(1, 2, 0).numpy())
draw(axs[0], head[0], "#D55E00", lw=1.6)
axs[0].set_title("the image and the box", fontsize=8)
for ax, v, t in zip(axs[1:], (exact, pool, align), ("from the full image", "RoI pooling, stride 8", "RoI Align, stride 8")):
    ax.imshow(v[0].permute(1, 2, 0).clamp(0, 1).numpy(), interpolation="nearest")
    ax.set_title(t, fontsize=8)
for ax in axs:
    ax.axis("off")
print(labplot.save(fig, "lab09_roialign"))

# 4. DETR's matching against a greedy one
g = torch.Generator().manual_seed(9)
Q, worse, excess, n_m = 12, 0, [], 200
for k in range(n_m):
    d = Mo.make_mosaic("val", k, 1, S)
    gb, gl = d["boxes"], d["labels"]
    if len(gb) > Q:
        continue
    pb = torch.cat([gb + torch.randn(len(gb), 4, generator=g) * 12,
                    torch.rand(Q - len(gb), 2, generator=g).repeat(1, 2) * 120 + torch.tensor([0.0, 0, 40, 40])])
    pb = torch.cat([torch.minimum(pb[:, :2], pb[:, 2:] - 4), torch.maximum(pb[:, :2] + 4, pb[:, 2:])], 1)
    prob = torch.softmax(2 * torch.randn(Q, 3, generator=g), 1)            # cat, dog, no object
    cost = A.detr_cost(prob, pb, gl, gb, S)
    q, m = A.assign(cost)
    used, total = set(), 0.0
    for mm in range(len(gb)):                                 # each box in turn takes its cheapest free query
        qq = next(x for x in cost[:, mm].argsort().tolist() if x not in used)
        used.add(qq)
        total += float(cost[qq, mm])
    best = float(cost[q, m].sum())
    worse += total > best + 1e-6
    excess.append(total - best)
print("\nDETR's matching of %d queries to the pets of %d mosaics: taking the pets one by one, each its cheapest free "
      "query, costs more than the Hungarian matching in %d of them (by %.3f on average when it does)"
      % (Q, n_m, worse, np.mean([e for e in excess if e > 1e-6]) if worse else 0.0))
