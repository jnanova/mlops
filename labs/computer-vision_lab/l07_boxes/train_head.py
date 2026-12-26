"""train_head.py (Lab 7): regressing ONE box, the pet's head, with the course backbone. Each image is squashed to
112 x 112 (so that no head is cut off) and passed once through the frozen backbone; a small head on its last stage
(256 maps of 7 x 7) predicts the box. Trained twice, the same way, with an L1 loss and with the GIoU loss of step
7.8, and measured by the IoU on the validation heads."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402
from torch import nn  # noqa: E402

import boxes as B  # noqa: E402
import cv  # noqa: E402
import labplot  # noqa: E402

labplot.setup()
torch.set_num_threads(min(4, torch.get_num_threads()))
SIZE = 112
EPOCHS = int(os.environ.get("EPOCHS", 40))
dev = cv.device()


def squashed(df):
    """The images squashed to SIZE x SIZE (normalised) and their head boxes in the new pixels."""
    xs, bs = [], []
    for r in df.itertuples():
        x = cv.read_image(r.name).float() / 255
        xs.append(F.interpolate(x[None], size=(SIZE, SIZE), mode="bilinear", antialias=True, align_corners=False)[0])
        sx, sy = SIZE / r.width, SIZE / r.height
        bs.append([r.head_x0 * sx, r.head_y0 * sy, r.head_x1 * sx, r.head_y1 * sy])
    return cv.normalise(torch.stack(xs)), torch.tensor(bs)


@torch.no_grad()
def last_stage(net, x):
    net.eval().to(dev)
    return torch.cat([net.features(x[i:i + 128].to(dev))[-1].cpu() for i in range(0, len(x), 128)])


class BoxHead(nn.Module):
    """256 maps of 7 x 7 -> (cx, cy, w, h) as fractions of the image (a sigmoid) -> a box in pixels (xyxy)."""

    def __init__(self):
        super().__init__()
        self.conv = nn.Sequential(nn.Conv2d(256, 64, 3, padding=1), nn.ReLU(inplace=True))
        self.fc = nn.Linear(64 * 7 * 7, 4)

    def forward(self, f):
        z = torch.sigmoid(self.fc(self.conv(f).flatten(1))) * SIZE
        return B.convert(z, "cxcywh", "xyxy")


train_df = cv.pets("train").query("heads == 1")
val_df = cv.pets("val").query("heads == 1")
with cv.Timer() as t:
    xtr, btr = squashed(train_df)
    xva, bva = squashed(val_df)
    backbone = cv.load_model("resnet_s_nette20")
    ftr, fva = last_stage(backbone, xtr), last_stage(backbone, xva)
print("%d training and %d validation images with one head box; backbone features in %.0f s"
      % (len(ftr), len(fva), t.seconds))


def train(loss_name):
    cv.seed(7)
    head = BoxHead().to(dev)
    opt = torch.optim.AdamW(head.parameters(), lr=1e-3, weight_decay=1e-2)
    for ep in range(EPOCHS):
        head.train()
        perm = torch.randperm(len(ftr))
        for i in range(0, len(perm), 64):
            k = perm[i:i + 64]
            p, tb = head(ftr[k].to(dev)), btr[k].to(dev)
            loss = F.l1_loss(p, tb) / SIZE if loss_name == "L1" else B.giou_loss(p, tb)
            opt.zero_grad()
            loss.backward()
            opt.step()
    head.eval()
    with torch.no_grad():
        return head(fva.to(dev)).cpu()


preds = {}
print("\nIoU of the predicted head box with the true one, validation images:")
print("  loss    mean IoU   IoU >= 0.5   IoU >= 0.75")
for name in ("L1", "GIoU"):
    p = train(name)
    iou = B.box_iou(p, bva).diagonal()
    preds[name] = p
    print("  %-5s   %.3f      %.3f        %.3f" % (name, iou.mean(), (iou >= 0.5).float().mean(),
                                                    (iou >= 0.75).float().mean()))
small = (bva[:, 2] - bva[:, 0]) * (bva[:, 3] - bva[:, 1]) < torch.quantile(B.box_area(bva), 0.25)
for name, p in preds.items():
    iou = B.box_iou(p, bva).diagonal()
    print("  %-5s   the smallest quarter of the heads: mean IoU %.3f; the rest %.3f"
          % (name, iou[small].mean(), iou[~small].mean()))

fig, axs = plt.subplots(1, 6, figsize=(9.6, 1.9))
show = [0, 50, 100, 150, 200, 250]
for ax, i in zip(axs, show):
    img = xva[i] * torch.tensor(cv.STD).view(3, 1, 1) + torch.tensor(cv.MEAN).view(3, 1, 1)
    ax.imshow(img.permute(1, 2, 0).clamp(0, 1).numpy())
    for b, colour, ls in ((bva[i], "#0072B2", "-"), (preds["L1"][i], "#E69F00", ":"), (preds["GIoU"][i], "#D55E00",
                                                                                         "--")):
        x0, y0, x1, y1 = b.tolist()
        ax.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, edgecolor=colour, ls=ls, lw=1.6))
    ax.set_title("IoU %.2f / %.2f" % (B.box_iou(preds["L1"][i:i + 1], bva[i:i + 1]).item(),
                                      B.box_iou(preds["GIoU"][i:i + 1], bva[i:i + 1]).item()), fontsize=8)
    ax.axis("off")
print(labplot.save(fig, "lab07_heads"))
