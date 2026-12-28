"""train_masks.py (Lab 12): a mask head on the course detector (models/centernet_mosaics.pt, frozen), trained on
training mosaics with the TRUE boxes as prompts; then on 300 validation mosaics: masks from true boxes, masks from
the detector's own boxes (mask AP against box AP), and panoptic quality."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import math  # noqa: E402

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402

import boxes_given as B  # noqa: E402
import centernet_given as Cn  # noqa: E402
import cv  # noqa: E402
import instances as I  # noqa: E402
import labplot  # noqa: E402
import mosaic_given as Mo  # noqa: E402

labplot.setup()
torch.set_num_threads(min(4, torch.get_num_threads()))
EPOCHS = int(os.environ.get("EPOCHS", 6))
N_TRAIN = int(os.environ.get("N_TRAIN", 1000))
S = 160
dev = cv.device()
print(cv.show_device(dev))
det = Cn.CenterNet(2)
det.load_state_dict(torch.load(cv.model_path("centernet_mosaics"), map_location="cpu", weights_only=True))
det = det.to(dev).eval()
for p in det.parameters():
    p.requires_grad_(False)


def batches(split, n, seed, bs=32):
    for i in range(0, n, bs):
        ms = [Mo.make_mosaic(split, k, seed, S) for k in range(i, min(n, i + bs))]
        yield torch.stack([cv.normalise(m["image"].float() / 255) for m in ms]), ms


@torch.no_grad()
def neck(x):
    _, f4, f8, f16 = det.backbone.features(x)
    return det.neck(f4, f8, f16)


cv.seed(12)
head = I.MaskHead().to(dev)
opt = torch.optim.AdamW(head.parameters(), lr=1e-3, weight_decay=1e-4)
steps, step = EPOCHS * math.ceil(N_TRAIN / 32), 0
for ep in range(1, EPOCHS + 1):
    head.train()
    tot, n = 0.0, 0
    with cv.Timer() as t:
        for x, ms in batches("train", N_TRAIN, 200 + ep):
            for g in opt.param_groups:
                g["lr"] = 1e-3 * 0.5 * (1 + math.cos(math.pi * step / steps))
            feat = neck(x.to(dev))
            tg, known = zip(*[I.mask_targets(m["inst"], torch.arange(1, len(m["boxes"]) + 1), m["boxes"]) for m in ms])
            tg, known = torch.cat(tg).to(dev), torch.cat(known).to(dev)
            logits = head(feat, [m["boxes"].to(dev) for m in ms])
            loss = (F.binary_cross_entropy_with_logits(logits, tg, reduction="none") * known).sum() / known.sum()
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
            tot, n, step = tot + loss.item(), n + 1, step + 1
    print("epoch %d  mask loss %.3f  %.0f s" % (ep, tot / n, t.seconds), flush=True)
torch.save(head.cpu().state_dict(), "maskhead.pt")
head.to(dev).eval()

# 1. Masks from the TRUE boxes (the box is the prompt), and from boxes 10 per cent off
g = torch.Generator().manual_seed(12)
ious, ious_off = [], []
val = list(batches("val", 300, 1))
with torch.no_grad():
    for x, ms in val:
        feat = neck(x.to(dev))
        for jit, store in ((0.0, ious), (0.1, ious_off)):
            bx = []
            for m in ms:
                b = m["boxes"].clone()
                wh = (b[:, 2:] - b[:, :2]).repeat(1, 2)
                bx.append(b + jit * wh * (2 * torch.rand(b.shape, generator=g) - 1))
            logits = head(feat, [b.to(dev) for b in bx]).cpu()
            k = 0
            for m, b in zip(ms, bx):
                probs = I.paste_masks(logits[k:k + len(b)], b, S, S)
                k += len(b)
                truth = torch.stack([m["inst"] == i for i in range(1, len(b) + 1)])
                store += I.mask_iou(probs > 0.5, truth, m["inst"] != 255).diagonal().tolist()
print("\nmasks prompted by the true boxes, %d validation pets: mean mask IoU %.3f (%.0f%% above 0.75); with each "
      "box corner moved up to 10%% of the box's size: %.3f" % (len(ious), np.mean(ious),
                                                              100 * np.mean(np.array(ious) > 0.75), np.mean(ious_off)))

# 2. Masks from the detector's boxes: box AP against mask AP; panoptic quality
dets, gts, mdets, counts = [], [], [], []
with torch.no_grad():
    for x, ms in val:
        xd = x.to(dev)
        found = [{k: v.cpu() for k, v in d.items()} for d in Cn.decode(det(xd), 4, 50, 0.05)]
        logits = head(neck(xd), [d["boxes"].to(dev) for d in found]).cpu()
        k = 0
        for m, d in zip(ms, found):
            probs = I.paste_masks(logits[k:k + len(d["boxes"])], d["boxes"], S, S)
            k += len(d["boxes"])
            dets.append(d)
            gts.append(dict(boxes=m["boxes"], labels=m["labels"]))
            mdets.append((probs > 0.5, d["scores"], d["labels"], m))
            keep = d["scores"] >= 0.3
            seg, cls = I.to_segments(probs[keep], d["scores"][keep], d["labels"][keep])
            gcls = {i + 1: int(c) for i, c in enumerate(m["labels"])}
            counts.append(I.pq_counts(seg, cls, m["inst"].long(), gcls, 2))


def mask_ap(thresholds):
    ap = torch.zeros(len(thresholds), 2)
    for ti, thr in enumerate(thresholds):
        for c in range(2):
            tps, scs, n = [], [], 0
            for pm, sc, lab, m in mdets:
                sel, gsel = lab == c, (m["labels"] == c).nonzero().squeeze(1)
                n += len(gsel)
                tp = torch.zeros(int(sel.sum()), dtype=torch.bool)
                if len(gsel) and sel.any():
                    iou = I.mask_iou(pm[sel], torch.stack([m["inst"] == int(i) + 1 for i in gsel]), m["inst"] != 255)
                    taken = torch.zeros(len(gsel), dtype=torch.bool)
                    for i in sc[sel].argsort(descending=True).tolist():
                        v = iou[i].masked_fill(taken, -1)
                        j = int(v.argmax())
                        if v[j] >= thr:
                            tp[i], taken[j] = True, True
                tps.append(tp)
                scs.append(sc[sel])
            ap[ti, c] = B.average_precision(torch.cat(tps), torch.cat(scs), n, "101")
    return ap.mean().item()


box = B.evaluate(dets, gts, 2, B.COCO_THRESHOLDS, "101")
print("the detector's own boxes as prompts: box AP %.3f (AP50 %.3f); mask AP %.3f (AP50 %.3f)"
      % (box["map"], box["map50"], mask_ap(B.COCO_THRESHOLDS), mask_ap((0.5,))))
r = I.pq(counts)
print("panoptic quality of the validation mosaics (cats and dogs as things, detections of score >= 0.3): PQ %.3f "
      "= SQ %.3f x RQ %.3f; cat %.3f, dog %.3f" % (r["pq"], r["sq"], r["rq"], *r["per_class"].tolist()))

fig, axs = plt.subplots(2, 4, figsize=(8.4, 4.4))
cmap = plt.get_cmap("tab10")
for j in range(4):
    pm, sc, lab, m = mdets[j]
    axs[0, j].imshow(m["image"].permute(1, 2, 0).numpy())
    show = m["image"].permute(1, 2, 0).numpy().astype(float) / 255 * 0.4
    keep = (sc >= 0.3).nonzero().squeeze(1)
    for c_i, i in enumerate(keep.tolist()):
        show[pm[i].numpy()] = 0.4 * show[pm[i].numpy()] + 0.6 * np.array(cmap(c_i % 10)[:3])
    axs[1, j].imshow(show)
    axs[1, j].set_title("%d mask%s (score >= 0.3)" % (len(keep), "" if len(keep) == 1 else "s"), fontsize=8)
for ax in axs.ravel():
    ax.axis("off")
print(labplot.save(fig, "lab12_masks"))
