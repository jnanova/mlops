"""centernet_given.py: given. The solution of l08_centernet/centernet.py (Lab 8), for the sessions that come after it.
Do not edit: tools/make_common.py writes this file from the lab's solution."""

# centernet.py (Lab 8): a detector that finds each object as the peak of a heatmap at its centre, and reads its
# width and height at that point (Zhou, Wang and Krahenbuhl, "Objects as Points", 2019).
#
#     draw_gaussian(heat, cx, cy, sx, sy)        a Gaussian bump of peak 1 at the cell (cx, cy), kept where it is higher
#     make_targets(boxes, labels, C, size, stride)   the targets of one image: heatmaps, sizes, offsets and their mask
#     focal_loss(logits, heat)                   CenterNet's focal loss, with the penalty reduced near each centre
#     CenterNet(num_classes, backbone)           ResNetS, a neck that upsamples to stride 4, and three heads
#     decode(out, stride, k, thr)                peaks of the heatmaps (3 x 3 max pooling) into scored boxes
# Output cells are stride x stride pixels of the input; the cell (i, j) covers x in [j stride, (j + 1) stride).
import math
import os
import sys

import torch
import torch.nn.functional as F
from torch import nn

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import cv  # noqa: E402

ALPHA = 0.54           # the spread of a bump against the box's size (TTFNet, Liu and others, 2019)


def draw_gaussian(heat, cx, cy, sx, sy):
    """heat: (h, w), changed in place. Draw g(x, y) = exp(-((x - cx)^2 / (2 sx^2) + (y - cy)^2 / (2 sy^2))) for every
    cell (x = column, y = row) within 3 sx and 3 sy of (cx, cy) (beyond that it is below 0.012: leave it out), and
    set heat to the larger of its value and g there (two objects near each other keep both peaks). cx, cy are whole
    numbers, so the peak is exactly 1."""
    h, w = heat.shape
    rx, ry = int(math.ceil(3 * sx)), int(math.ceil(3 * sy))
    x0, x1 = max(0, cx - rx), min(w, cx + rx + 1)
    y0, y1 = max(0, cy - ry), min(h, cy + ry + 1)
    xs = torch.arange(x0, x1, dtype=heat.dtype) - cx
    ys = torch.arange(y0, y1, dtype=heat.dtype) - cy
    g = torch.exp(-(ys[:, None] ** 2 / (2 * sy ** 2) + xs[None, :] ** 2 / (2 * sx ** 2)))
    heat[y0:y1, x0:x1] = torch.maximum(heat[y0:y1, x0:x1], g)


def make_targets(boxes, labels, num_classes, size, stride=4):
    """The targets of one image of size x size pixels, on an output grid of h = w = size // stride cells.
    For each box (x0, y0, x1, y1) of class c: its centre in cells, (cx, cy) = ((x0 + x1) / 2 / stride, (y0 + y1) / 2
    / stride); the cell that holds it, (j, i) = (floor cx, floor cy), clamped to the grid; its size in cells
    (bw, bh) = ((x1 - x0) / stride, (y1 - y0) / stride). Then
        heat[c]: draw_gaussian at (j, i) with sx = ALPHA bw / 6, sy = ALPHA bh / 6 (at least 0.5 each);
        wh[:, i, j] = (bw, bh); off[:, i, j] = (cx - j, cy - i), the part of the centre that the cell loses;
        mask[i, j] = 1.
    Return dict(heat (C, h, w), wh (2, h, w), off (2, h, w), mask (h, w)), all float32."""
    h = w = size // stride
    heat = torch.zeros(num_classes, h, w)
    wh = torch.zeros(2, h, w)
    off = torch.zeros(2, h, w)
    mask = torch.zeros(h, w)
    for (x0, y0, x1, y1), c in zip(boxes.tolist(), labels.tolist()):
        cx, cy = (x0 + x1) / 2 / stride, (y0 + y1) / 2 / stride
        j, i = min(max(int(math.floor(cx)), 0), w - 1), min(max(int(math.floor(cy)), 0), h - 1)
        bw, bh = (x1 - x0) / stride, (y1 - y0) / stride
        draw_gaussian(heat[c], j, i, max(0.5, ALPHA * bw / 6), max(0.5, ALPHA * bh / 6))
        wh[:, i, j] = torch.tensor([bw, bh])
        off[:, i, j] = torch.tensor([cx - j, cy - i])
        mask[i, j] = 1.0
    return dict(heat=heat, wh=wh, off=off, mask=mask)


def focal_loss(logits, heat):
    """logits, heat: (N, C, h, w). p = sigmoid(logits). At a centre (heat == 1): -(1 - p)^2 log p. Elsewhere:
    -(1 - heat)^4 p^2 log(1 - p): a cell near a centre (heat close to 1) is hardly punished for a high p. The sum
    over every cell, divided by the number of centres (at least 1). Use F.logsigmoid for log p and log(1 - p)
    (log(1 - p) = logsigmoid(-logits)): never log of a probability that may be 0."""
    p = torch.sigmoid(logits)
    pos = heat.eq(1).float()
    pos_loss = -((1 - p) ** 2) * F.logsigmoid(logits) * pos
    neg_loss = -((1 - heat) ** 4) * p ** 2 * F.logsigmoid(-logits) * (1 - pos)
    return (pos_loss.sum() + neg_loss.sum()) / pos.sum().clamp(min=1)


def _head(cin, cout, bias=0.0):
    h = nn.Sequential(nn.Conv2d(cin, cin, 3, padding=1), nn.ReLU(inplace=True), nn.Conv2d(cin, cout, 1))
    nn.init.constant_(h[-1].bias, bias)
    return h


def _conv_bn_relu(c):
    return nn.Sequential(nn.Conv2d(c, c, 3, padding=1, bias=False), nn.BatchNorm2d(c), nn.ReLU(inplace=True))


class UpNeck(nn.Module):
    """From the stage outputs of ResNetS at strides 4, 8 and 16 (64, 128 and 256 channels) to one map of `width`
    channels at stride 4, top-down as in a feature pyramid: each coarser map is upsampled and added to the next."""

    def __init__(self, width=64):
        super().__init__()
        self.lat16 = nn.Conv2d(256, width, 1)
        self.lat8 = nn.Conv2d(128, width, 1)
        self.lat4 = nn.Conv2d(64, width, 1)
        self.smooth8 = _conv_bn_relu(width)
        self.smooth4 = _conv_bn_relu(width)

    def forward(self, f4, f8, f16):
        """x = lat16(f16); x = smooth8(upsampled x + lat8(f8)); x = smooth4(upsampled x + lat4(f4)); return x.
        Upsample by F.interpolate(scale_factor=2, mode="bilinear", align_corners=False)."""
        up = lambda t: F.interpolate(t, scale_factor=2, mode="bilinear", align_corners=False)  # noqa: E731
        x = self.lat16(f16)
        x = self.smooth8(up(x) + self.lat8(f8))
        return self.smooth4(up(x) + self.lat4(f4))


class CenterNet(nn.Module):
    """ResNetS (its stages at strides 2, 4, 8, 16) + UpNeck + three heads at stride 4: heat (C maps, biased to start
    near p = 0.1 everywhere), wh (2) and off (2). forward returns dict(heat=logits, wh=..., off=...)."""

    def __init__(self, num_classes=2, backbone=None):
        super().__init__()
        self.backbone = backbone if backbone is not None else cv.ResNetS(20)
        self.backbone.head = nn.Identity()
        self.neck = UpNeck(64)
        self.heat = _head(64, num_classes, bias=-math.log((1 - 0.1) / 0.1))
        self.wh = _head(64, 2)
        self.off = _head(64, 2)

    def forward(self, x):
        _, f4, f8, f16 = self.backbone.features(x)
        y = self.neck(f4, f8, f16)
        return dict(heat=self.heat(y), wh=self.wh(y), off=self.off(y))


def detection_loss(out, tg, wh_weight=0.1):
    """The focal loss of the heatmaps + wh_weight times the L1 loss of the sizes + the L1 loss of the offsets, both
    only at the centres (mask) and divided by the number of centres."""
    m = tg["mask"][:, None]
    n = tg["mask"].sum().clamp(min=1)
    l_heat = focal_loss(out["heat"], tg["heat"])
    l_wh = (F.l1_loss(out["wh"], tg["wh"], reduction="none") * m).sum() / n
    l_off = (F.l1_loss(out["off"], tg["off"], reduction="none") * m).sum() / n
    return l_heat + wh_weight * l_wh + l_off, (l_heat.item(), l_wh.item(), l_off.item())


@torch.no_grad()
def decode(out, stride=4, k=50, thr=0.05):
    """out: the dict of CenterNet for a batch. p = sigmoid(heat); a cell is a peak if it equals the 3 x 3 max pool
    of p around it (stride 1, padding 1), else it is set to 0. Take the k highest peaks over all classes and cells;
    for a peak of class c at cell (i, j) with score s, the box has centre ((j + off_x) stride, (i + off_y) stride)
    and size (w stride, h stride) from wh at that cell. Keep the peaks with s >= thr. Return a list (one per image)
    of dict(boxes (n, 4) xyxy in input pixels, scores (n,), labels (n,)). No NMS: the max pooling does its work."""
    p = torch.sigmoid(out["heat"])
    N, C, h, w = p.shape
    keep = (p == F.max_pool2d(p, 3, stride=1, padding=1)).float()
    p = p * keep
    scores, idx = p.view(N, -1).topk(min(k, C * h * w))
    cls = idx // (h * w)
    cell = idx % (h * w)
    i, j = (cell // w).float(), (cell % w).float()
    res = []
    for n in range(N):
        wh = out["wh"][n].view(2, -1)[:, cell[n]]
        off = out["off"][n].view(2, -1)[:, cell[n]]
        cx, cy = (j[n] + off[0]) * stride, (i[n] + off[1]) * stride
        bw, bh = wh[0] * stride, wh[1] * stride
        b = torch.stack([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2], 1)
        ok = scores[n] >= thr
        res.append(dict(boxes=b[ok], scores=scores[n][ok], labels=cls[n][ok]))
    return res
