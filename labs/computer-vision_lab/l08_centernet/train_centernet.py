"""train_centernet.py (Lab 8): the detector of centernet.py trained on pet mosaics (new mosaics every epoch), starting
from the course backbone, and measured on 300 fixed validation mosaics (mean average precision, COCO's way).
Saves centernet.pt."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import math  # noqa: E402

import matplotlib.pyplot as plt  # noqa: E402
import torch  # noqa: E402

import boxes_given as B  # noqa: E402
import centernet as Cn  # noqa: E402
import cv  # noqa: E402
import labplot  # noqa: E402
import mosaic_given as Mo  # noqa: E402

labplot.setup()
torch.set_num_threads(min(4, torch.get_num_threads()))
EPOCHS = int(os.environ.get("EPOCHS", 8))
N_TRAIN = int(os.environ.get("N_TRAIN", 1200))
SIZE, STRIDE, VAL_SEED = 160, 4, 1
dev = cv.device()
print(cv.show_device(dev))


class WithTargets(torch.utils.data.Dataset):
    """Mosaics with their CenterNet targets and their boxes."""

    def __init__(self, split, n, seed):
        self.m = Mo.Mosaics(split, n, seed, SIZE)

    def __len__(self):
        return len(self.m)

    def __getitem__(self, k):
        d = self.m[k]
        tg = Cn.make_targets(d["boxes"], d["labels"], 2, SIZE, STRIDE)
        return cv.normalise(d["image"].float() / 255), tg, d["boxes"], d["labels"]


def collate(items):
    x = torch.stack([i[0] for i in items])
    tg = {k: torch.stack([i[1][k] for i in items]) for k in items[0][1]}
    return x, tg, [i[2] for i in items], [i[3] for i in items]


def loader(split, n, seed, shuffle):
    return torch.utils.data.DataLoader(WithTargets(split, n, seed), batch_size=32, shuffle=shuffle, num_workers=2,
                                       collate_fn=collate)


@torch.no_grad()
def detect(net, ld):
    net.eval()
    dets, gts = [], []
    for x, _, boxes, labels in ld:
        dets += Cn.decode(net(x.to(dev)), STRIDE, 50, 0.05)
        gts += [dict(boxes=b, labels=lab) for b, lab in zip(boxes, labels)]
    return [{k: v.cpu() for k, v in d.items()} for d in dets], gts


cv.seed(8)
net = Cn.CenterNet(2, backbone=cv.load_model("resnet_s_nette20")).to(dev)
body = list(net.backbone.parameters())
ids = {id(p) for p in body}
rest = [p for p in net.parameters() if id(p) not in ids]
opt = torch.optim.AdamW([dict(params=body, lr=2e-4), dict(params=rest, lr=2e-3)], weight_decay=1e-4)
base = [g["lr"] for g in opt.param_groups]
val = loader("val", 300, VAL_SEED, False)
steps = EPOCHS * math.ceil(N_TRAIN / 32)
step = 0
print("CenterNet on pet mosaics (%d x %d, stride %d): %d parameters; %d epochs of %d new mosaics"
      % (SIZE, SIZE, STRIDE, cv.count_params(net), EPOCHS, N_TRAIN))
for ep in range(1, EPOCHS + 1):
    net.train()
    tot = torch.zeros(4)
    with cv.Timer() as t:
        for x, tg, _, _ in loader("train", N_TRAIN, 100 + ep, True):
            f = min(1.0, (step + 1) / 50) * 0.5 * (1 + math.cos(math.pi * step / steps))
            for g, b in zip(opt.param_groups, base):
                g["lr"] = b * f
            out = net(x.to(dev))
            loss, parts = Cn.detection_loss(out, {k: v.to(dev) for k, v in tg.items()})
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
            tot += torch.tensor([loss.item(), *parts])
            step += 1
    n = math.ceil(N_TRAIN / 32)
    dets, gts = detect(net, val)
    r = B.evaluate(dets, gts, 2, (0.5,), "101")
    print("epoch %d  loss %.3f (heat %.3f, size %.3f, offset %.3f)  val AP50 %.3f  %.0f s"
          % (ep, *(tot / n).tolist(), r["map"], t.seconds), flush=True)
torch.save(net.cpu().state_dict(), "centernet.pt")
net.to(dev)

dets, gts = detect(net, val)
coco = B.evaluate(dets, gts, 2, B.COCO_THRESHOLDS, "101")
print("\nvalidation mosaics (%d pets): AP 0.5:0.95 %.3f, AP50 %.3f; by class: cat %.3f, dog %.3f (AP 0.5:0.95)"
      % (sum(len(g["boxes"]) for g in gts), coco["map"], coco["map50"], *coco["ap"].nanmean(0).tolist()))

fig, axs = plt.subplots(2, 4, figsize=(8.4, 4.4))
for ax, k in zip(axs.ravel(), range(8)):
    d = Mo.make_mosaic("val", k, VAL_SEED, SIZE)
    ax.imshow(d["image"].permute(1, 2, 0).numpy())
    for b in d["boxes"]:
        x0, y0, x1, y1 = b.tolist()
        ax.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, edgecolor="white", lw=2.4))
    keep = dets[k]["scores"] >= 0.3
    for b, s, c in zip(dets[k]["boxes"][keep], dets[k]["scores"][keep], dets[k]["labels"][keep]):
        x0, y0, x1, y1 = b.tolist()
        col = "#D55E00" if c == 0 else "#0072B2"
        ax.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, edgecolor=col, lw=1.4,
                                   ls="-" if c == 0 else "--"))
        ax.text(x0 + 1, y0 + 1, "%s %.2f" % (Mo.SPECIES_NAMES[c], s), fontsize=6, color="white", va="top",
                bbox=dict(facecolor=col, edgecolor="none", pad=0.8))
    ax.axis("off")
print(labplot.save(fig, "lab08_detections"))
