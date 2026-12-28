"""anchors.py (Lab 9): what Faster R-CNN, RetinaNet and DETR do with boxes before and after the network.

    make_anchors(h, w, stride, sizes, ratios)     a box of each size and shape centred on every cell of a feature map
    label_anchors(anchors, gt, pos, neg)          positive, negative or ignored, and the true box of each anchor
    encode(anchors, gt) / decode(anchors, deltas) a box as four numbers relative to its anchor, and back
    roi_align(feat, rois, out, scale, sampling)   a fixed-size feature grid for each box, by bilinear sampling
    detr_cost(prob, pboxes, labels, gboxes, size) the cost of matching each query of DETR to each true box
    assign(cost)                                  the matching of least total cost (the Hungarian algorithm, SciPy)
Boxes are (N, 4) float tensors (x0, y0, x1, y1) in input pixels.
"""
import math
import os
import sys

import torch
from scipy.optimize import linear_sum_assignment

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import boxes_given as B  # noqa: E402


def make_anchors(h, w, stride, sizes=(32, 64), ratios=(0.5, 1.0, 2.0)):
    """Anchors on a feature map of h x w cells, each cell stride x stride input pixels. Cell (i, j) has its centre at
    ((j + 0.5) stride, (i + 0.5) stride). At each cell, for each size s and then each ratio r (= height / width) in
    that order, a box of width s / sqrt(r) and height s sqrt(r) (its area s^2) centred there. Order: cells row by
    row, and within a cell sizes outer, ratios inner. Return (h w len(sizes) len(ratios), 4)."""
    # TODO 9.1: Anchors
    raise NotImplementedError("TODO 9.1")


def label_anchors(anchors, gt, pos=0.5, neg=0.4):
    """IoU of every anchor with every true box (gt (M, 4), M >= 1). Each anchor's best box: matched = argmax over
    the boxes, best = that IoU. label = 1 if best >= pos, 0 (background) if best < neg, -1 (ignored in the loss) in
    between. Then, so that no box is left without an anchor: for each true box, every anchor whose IoU with it equals
    that box's largest IoU over all anchors (ties included), if that IoU is above 0, gets label 1 (keeping its own
    matched). Return (labels (N,) long, matched (N,) long). torchvision's Matcher does the same."""
    # TODO 9.2: Labelling anchors
    raise NotImplementedError("TODO 9.2")


def encode(anchors, gt):
    """The deltas of Faster R-CNN, box gt[i] relative to anchors[i] (both (N, 4)): with centres (x, y) and sizes
    (w, h), dx = (x_g - x_a) / w_a, dy = (y_g - y_a) / h_a, dw = log(w_g / w_a), dh = log(h_g / h_a). Return (N, 4)."""
    # TODO 9.3: Box deltas
    raise NotImplementedError("TODO 9.3")


def decode(anchors, deltas):
    """The inverse of encode: the boxes (N, 4) xyxy that the deltas describe relative to the anchors."""
    # TODO 9.4: From deltas back to boxes
    raise NotImplementedError("TODO 9.4")


def _bilinear(feat, y, x):
    """feat (C, H, W); y, x (P,) in feature pixels with centres at whole numbers. The rules of torchvision's kernel:
    0 outside [-1, H] x [-1, W]; clamped to the image within one pixel of it."""
    C, H, W = feat.shape
    out = (y < -1) | (y > H) | (x < -1) | (x > W)
    y, x = y.clamp(min=0), x.clamp(min=0)
    y0, x0 = y.floor().long(), x.floor().long()
    ylast, xlast = y0 >= H - 1, x0 >= W - 1
    y0, x0 = y0.clamp(max=H - 1), x0.clamp(max=W - 1)
    y = torch.where(ylast, y0.to(y.dtype), y)
    x = torch.where(xlast, x0.to(x.dtype), x)
    y1, x1 = (y0 + 1).clamp(max=H - 1), (x0 + 1).clamp(max=W - 1)
    ly, lx = y - y0, x - x0
    v = (feat[:, y0, x0] * (1 - ly) * (1 - lx) + feat[:, y0, x1] * (1 - ly) * lx + feat[:, y1, x0] * ly * (1 - lx)
         + feat[:, y1, x1] * ly * lx)
    return v * (~out)


def roi_align(feat, rois, out=7, scale=1 / 16, sampling=2):
    """feat (C, H, W) a feature map whose pixel (i, j) has its centre at input pixel ((j + 0.5) / scale, (i + 0.5) /
    scale); rois (K, 4) in input pixels. For each roi: its corners in feature pixels, x * scale - 0.5 (so that
    feature-pixel centres fall on whole numbers: "aligned"); cut it into out x out bins; in each bin take sampling x
    sampling points at the centres of a regular sub-grid, sample feat there with _bilinear, and average them.
    No rounding anywhere. Return (K, C, out, out); it equals torchvision.ops.roi_align(aligned=True)."""
    # TODO 9.5: RoI Align by hand
    raise NotImplementedError("TODO 9.5")


def detr_cost(prob, pboxes, labels, gboxes, size, w_cls=1.0, w_l1=5.0, w_giou=2.0):
    """DETR's matching cost (Carion and others, 2020). prob (Q, K): each query's class probabilities; pboxes (Q, 4)
    its box; labels (M,), gboxes (M, 4) the truth; size: the image's side, to make boxes fractions. Cost (Q, M) =
    - w_cls prob[q, labels[m]]  +  w_l1 |cxcywh(pboxes[q]) - cxcywh(gboxes[m])|_1 / size  -  w_giou GIoU(q, m)."""
    # TODO 9.6: DETR's matching cost
    raise NotImplementedError("TODO 9.6")


def assign(cost):
    """(query indices, box indices) of the one-to-one matching of least total cost (scipy's linear_sum_assignment:
    the Hungarian algorithm, cubic in the number of queries). Every true box gets one query; the other queries are
    "no object"."""
    q, m = linear_sum_assignment(cost.detach().cpu().numpy())
    return torch.as_tensor(q, dtype=torch.long), torch.as_tensor(m, dtype=torch.long)
