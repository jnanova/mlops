"""analyse_detector.py (Lab 9): the course's trained detector (the network of Lab 8, trained longer by the course:
models/centernet_mosaics.pt) analysed on the validation mosaics: AP by the size of the pets, and every detection
sorted by what went wrong; then, once, the locked test mosaics."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import torch  # noqa: E402

import boxes_given as B  # noqa: E402
import centernet_given as Cn  # noqa: E402
import cv  # noqa: E402
import labplot  # noqa: E402
import mosaic_given as Mo  # noqa: E402

labplot.setup()
torch.set_num_threads(min(4, torch.get_num_threads()))
S, STRIDE = 160, 4
SIZES = {"small (side < 40)": (0, 40), "medium (40-80)": (40, 80), "large (80 and over)": (80, 1e9)}
dev = cv.device()
net = Cn.CenterNet(2)
net.load_state_dict(torch.load(cv.model_path("centernet_mosaics"), map_location="cpu", weights_only=True))
net = net.to(dev).eval()


@torch.no_grad()
def run(split, seed, n=300):
    ms = [Mo.make_mosaic(split, k, seed, S) for k in range(n)]
    dets = []
    for i in range(0, n, 50):
        x = torch.stack([cv.normalise(m["image"].float() / 255) for m in ms[i:i + 50]]).to(dev)
        dets += [{k: v.cpu() for k, v in d.items()} for d in Cn.decode(net(x), STRIDE, 50, 0.05)]
    return dets, [dict(boxes=m["boxes"], labels=m["labels"]) for m in ms]


def side(b):
    return torch.sqrt((b[:, 2] - b[:, 0]).clamp(min=0) * (b[:, 3] - b[:, 1]).clamp(min=0))


def by_size(dets, gts):
    """AP 0.5:0.95 for each size range: the pets of that size, and the detections of that size (a simple version
    of COCO's rule, which instead ignores detections that match a pet of another size)."""
    out = {}
    for name, (lo, hi) in SIZES.items():
        keep = lambda b: (side(b) >= lo) & (side(b) < hi)  # noqa: E731
        g2 = [dict(boxes=g["boxes"][keep(g["boxes"])], labels=g["labels"][keep(g["boxes"])]) for g in gts]
        d2 = [{k: v[keep(d["boxes"])] for k, v in d.items()} for d in dets]
        out[name] = (B.evaluate(d2, g2, 2, B.COCO_THRESHOLDS, "101")["map"], sum(len(g["boxes"]) for g in g2))
    return out


def mx(t):
    return float(t.max()) if t.numel() else 0.0


def errors(dets, gts, thr=0.3):
    """Each detection of score >= thr is: correct (IoU >= 0.5 with a pet of its class not yet found), duplicate
    (such a pet, already found), wrong class (IoU >= 0.5 with a pet of the other class), poor box (0.1 <= IoU < 0.5),
    or background (IoU < 0.1 with every pet). Pets never found are misses."""
    kinds = dict(correct=0, duplicate=0, wrong_class=0, poor_box=0, background=0)
    missed_sides = []
    for d, g in zip(dets, gts):
        keep = d["scores"] >= thr
        db, dl, ds = d["boxes"][keep], d["labels"][keep], d["scores"][keep]
        found = torch.zeros(len(g["boxes"]), dtype=torch.bool)
        iou = B.box_iou(db, g["boxes"]) if len(db) and len(g["boxes"]) else torch.zeros(len(db), len(g["boxes"]))
        for i in ds.argsort(descending=True).tolist():
            v = iou[i]
            vs = v * (g["labels"] == dl[i])                     # IoU with the pets of the same class only
            free = vs.masked_fill(found, 0)
            if mx(free) >= 0.5:
                found[int(free.argmax())] = True
                kinds["correct"] += 1
            elif mx(vs) >= 0.5:
                kinds["duplicate"] += 1
            elif mx(v) >= 0.5:
                kinds["wrong_class"] += 1
            elif mx(v) >= 0.1:
                kinds["poor_box"] += 1
            else:
                kinds["background"] += 1
        missed_sides += side(g["boxes"][~found]).tolist()
    return kinds, missed_sides


dets, gts = run("val", 1)
r = B.evaluate(dets, gts, 2, B.COCO_THRESHOLDS, "101")
print("the course detector on 300 validation mosaics (%d pets): AP 0.5:0.95 %.3f, AP50 %.3f, AP75 %.3f"
      % (sum(len(g["boxes"]) for g in gts), r["map"], r["map50"], float(r["ap"][5].nanmean())))
for name, (ap, n) in by_size(dets, gts).items():
    print("  %-22s %4d pets  AP %.3f" % (name, n, ap))
kinds, missed = errors(dets, gts)
total = sum(len(g["boxes"]) for g in gts)
print("detections with score >= 0.3: " + ", ".join("%s %d" % (k.replace("_", " "), v) for k, v in kinds.items()))
print("pets missed: %d of %d (%.1f%%); median side of a missed pet %.0f pixels, of all pets %.0f"
      % (len(missed), total, 100 * len(missed) / total, np.median(missed) if missed else 0,
         float(torch.cat([side(g["boxes"]) for g in gts]).median())))
fig, ax = plt.subplots(figsize=(5.6, 2.6))
names = [k.replace("_", " ") for k in kinds] + ["missed"]
vals = list(kinds.values()) + [len(missed)]
ax.barh(names[::-1], vals[::-1], color=[labplot.PALETTE[k % 8] for k in range(len(vals))][::-1])
for y, v in enumerate(vals[::-1]):
    ax.text(v, y, " %d" % v, va="center", fontsize=8)
ax.set_xlabel("count (score threshold 0.3)")
ax.set_title("What the detector's answers were")
print(labplot.save(fig, "lab09_errors"))

# THE LOCKED TEST MOSAICS, ONCE
dets, gts = run("test", 2)
r = B.evaluate(dets, gts, 2, B.COCO_THRESHOLDS, "101")
print("\nTHE LOCKED TEST MOSAICS (300, from the test images, opened once; %d pets): AP 0.5:0.95 %.3f, AP50 %.3f"
      % (sum(len(g["boxes"]) for g in gts), r["map"], r["map50"]))
for name, (ap, n) in by_size(dets, gts).items():
    print("  %-22s %4d pets  AP %.3f" % (name, n, ap))
