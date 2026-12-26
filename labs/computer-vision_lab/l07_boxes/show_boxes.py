"""show_boxes.py (Lab 7): how unforgiving IoU is for small boxes; non-maximum suppression on a cloud of candidate
boxes; and a precision-recall curve, its envelope and its average precision, for a simulated detector of the pets'
heads."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import torch  # noqa: E402

import boxes as B  # noqa: E402
import cv  # noqa: E402
import labplot  # noqa: E402

labplot.setup()


def draw(ax, b, colour, ls="-", lw=1.5):
    x0, y0, x1, y1 = [float(v) for v in b]
    ax.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, edgecolor=colour, ls=ls, lw=lw))


# 1. IoU and size
print("IoU of a square box with a copy moved d pixels to the right:")
print("  side   d = 2    d = 4    d = 8")
fig, ax = plt.subplots(figsize=(5.4, 2.9))
for s, ls in zip((16, 32, 64, 128), ("-", "--", "-.", ":")):
    d = np.arange(0, 33)
    iou = np.clip(s - d, 0, None) / (s + d)
    ax.plot(d, iou, ls=ls, label="side %d" % s)
    print("  %4d   %.3f    %.3f    %.3f" % (s, (s - 2) / (s + 2), (s - 4) / (s + 4), (s - 8) / (s + 8)))
ax.axhline(0.5, color="black", lw=0.8)
ax.set_xlabel("shift d in pixels")
ax.set_ylabel("IoU")
ax.set_title("The same shift costs a small box more")
ax.legend()
print(labplot.save(fig, "lab07_iou_size"))

# 2. NMS on candidate boxes
row = cv.pets("val").query("heads == 1").iloc[3]
img = cv.read_rgb(row["name"])
head = torch.tensor([[row.head_x0, row.head_y0, row.head_x1, row.head_y1]])
g = torch.Generator().manual_seed(7)
w = float(head[0, 2] - head[0, 0])
pet = torch.tensor([[row.pet_x0, row.pet_y0, row.pet_x1, row.pet_y1]], dtype=torch.float32)
cands = torch.cat([head + torch.randn(11, 4, generator=g) * 0.12 * w,                   # around the head
                   pet + torch.randn(4, 4, generator=g) * 0.05 * float(pet[0, 2] - pet[0, 0])])  # the whole pet
cands = torch.cat([torch.minimum(cands[:, :2], cands[:, 2:]), torch.maximum(cands[:, :2], cands[:, 2:])], 1)
iou = B.box_iou(cands, head)[:, 0]
scores = torch.cat([(iou[:11] + 0.15 * torch.randn(11, generator=g)).clamp(0.05, 0.99),
                    0.3 + 0.2 * torch.rand(4, generator=g)])
keep = B.nms(cands, scores, 0.5)
print("\n%s: %d candidate boxes (11 around the head, 4 around the whole pet); after NMS at IoU 0.5, %d left: scores %s, IoU with the true box %s"
      % (row["name"], len(cands), len(keep), [round(float(scores[k]), 2) for k in keep],
         [round(float(iou[k]), 2) for k in keep]))
fig, axs = plt.subplots(1, 2, figsize=(7.4, 3.0))
for ax, idx, title in ((axs[0], range(len(cands)), "%d candidates" % len(cands)),
                       (axs[1], keep.tolist(), "after NMS (IoU above 0.5 removed)")):
    ax.imshow(img)
    for k in idx:
        draw(ax, cands[k], "#D55E00", lw=1.0 + 2 * float(scores[k]))
    draw(ax, head[0], "#0072B2", ls="--", lw=1.5)
    ax.set_title(title, fontsize=9)
    ax.axis("off")
print(labplot.save(fig, "lab07_nms"))

# 3. A simulated detector and its precision-recall curve
val = cv.pets("val").query("heads == 1")
g = torch.Generator().manual_seed(8)
dets, gts = [], []
for r in val.itertuples():
    t = torch.tensor([[r.head_x0, r.head_y0, r.head_x1, r.head_y1]])
    side = float((t[0, 2] - t[0, 0] + t[0, 3] - t[0, 1]) / 2)
    found = torch.rand(1, generator=g).item() < 0.9                     # misses one head in ten
    d = t + torch.randn(1, 4, generator=g) * 0.08 * side if found else torch.zeros(0, 4)
    n_false = int(torch.randint(0, 3, (1,), generator=g))
    xy = torch.rand(n_false, 2, generator=g) * torch.tensor([r.width - 30.0, r.height - 30.0])
    f = torch.cat([xy, xy + 20 + 10 * torch.rand(n_false, 2, generator=g)], 1)
    b = torch.cat([d, f])
    b = torch.cat([torch.minimum(b[:, :2], b[:, 2:]), torch.maximum(b[:, :2], b[:, 2:])], 1)
    s = torch.cat([0.5 + 0.5 * torch.rand(len(d), generator=g), 0.7 * torch.rand(n_false, generator=g)])
    dets.append(dict(boxes=b, scores=s, labels=torch.zeros(len(b), dtype=torch.long)))
    gts.append(dict(boxes=t, labels=torch.zeros(1, dtype=torch.long)))
for mode in ("all", "101"):
    r50 = B.evaluate(dets, gts, 1, (0.5,), mode)["map"]
    r75 = B.evaluate(dets, gts, 1, (0.75,), mode)["map"]
    rc = B.evaluate(dets, gts, 1, B.COCO_THRESHOLDS, mode)
    print("\nsimulated detector on %d validation heads, AP by %s points: AP50 %.3f, AP75 %.3f, AP 0.5:0.95 %.3f"
          % (len(val), mode, r50, r75, rc["map"]) + (" (by threshold: %s)" % ", ".join("%.2f" % v for v in
                                                                                    rc["ap"][:, 0].tolist())
                                                     if mode == "101" else ""))
tp = torch.cat([B.match(d["boxes"], d["scores"], gg["boxes"], 0.5) for d, gg in zip(dets, gts)])
sc = torch.cat([d["scores"] for d in dets])
o = sc.argsort(descending=True, stable=True)
ctp = tp[o].double().cumsum(0)
rec, prec = ctp / len(val), ctp / torch.arange(1, len(o) + 1)
env = prec.flip(0).cummax(0).values.flip(0)
fig, ax = plt.subplots(figsize=(5.0, 3.2))
ax.plot(rec, prec, lw=1, color="#999999", label="precision after each detection")
ax.plot(rec, env, lw=2, label="envelope (its area is AP)")
ax.fill_between(rec.numpy(), env.numpy(), step=None, alpha=0.15)
ax.set_xlabel("recall")
ax.set_ylabel("precision")
ax.set_xlim(0, 1)
ax.set_ylim(0, 1.02)
ax.set_title("Precision against recall, IoU 0.5")
ax.legend(loc="lower left")
print(labplot.save(fig, "lab07_pr"))
