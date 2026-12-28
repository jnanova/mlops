"""boxes_given.py: given. The solution of l07_boxes/boxes.py (Lab 7), for the sessions that come after it.
Do not edit: tools/make_common.py writes this file from the lab's solution."""

# boxes.py (Lab 7): the arithmetic of boxes on which every detector rests, and the measure of detectors.
#
#     convert(b, src, dst)                 between the formats "xyxy", "xywh" and "cxcywh"
#     box_iou(a, b)                        the intersection over union of every box of a with every box of b
#     giou(a, b)                           generalised IoU (Rezatofighi and others, 2019): IoU minus the share of the
#                                          smallest enclosing box that neither box covers
#     nms(boxes, scores, thr)              greedy non-maximum suppression
#     classwise_nms(boxes, scores, classes, thr)   the same within each class only
#     match(det, scores, gt, thr)          which detections are true positives, matching greedily by score
#     average_precision(tp, scores, n_gt, mode)    the area under the precision-recall curve: "all" points or "101"
#     giou_loss(pred, target)              the mean of 1 - GIoU over pairs of boxes, a loss for box regression
#     evaluate(dets, gts, num_classes, thresholds, mode)   mean AP over the classes and the IoU thresholds
# Boxes are float tensors (N, 4) in "xyxy" format unless said otherwise: (x0, y0, x1, y1), x0 <= x1, y0 <= y1.
import torch


def convert(b, src, dst):
    """Convert boxes b (N, 4) from format src to format dst, each one of "xyxy" (corners), "xywh" (top-left corner,
    width, height: COCO's files) and "cxcywh" (centre, width, height: what YOLO and DETR predict). Go through xyxy."""
    b = torch.as_tensor(b).float() if not torch.is_tensor(b) else b
    if src == "xywh":
        x, y, w, h = b.unbind(-1)
        b = torch.stack([x, y, x + w, y + h], -1)
    elif src == "cxcywh":
        cx, cy, w, h = b.unbind(-1)
        b = torch.stack([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], -1)
    x0, y0, x1, y1 = b.unbind(-1)
    if dst == "xyxy":
        return b
    if dst == "xywh":
        return torch.stack([x0, y0, x1 - x0, y1 - y0], -1)
    return torch.stack([(x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0], -1)


def box_area(b):
    return (b[:, 2] - b[:, 0]).clamp(min=0) * (b[:, 3] - b[:, 1]).clamp(min=0)


def box_iou(a, b):
    """(N, M): the area of the intersection of a[i] and b[j] over the area of their union. All pairs at once by
    broadcasting: the intersection's corners are the max of the top-left corners and the min of the bottom-right
    corners, and its width and height are clamped at 0 when the boxes do not meet."""
    lt = torch.maximum(a[:, None, :2], b[None, :, :2])
    rb = torch.minimum(a[:, None, 2:], b[None, :, 2:])
    wh = (rb - lt).clamp(min=0)
    inter = wh[..., 0] * wh[..., 1]
    return inter / (box_area(a)[:, None] + box_area(b)[None, :] - inter)


def giou(a, b):
    """(N, M): IoU - (C - U) / C, where U is the area of the union of the two boxes and C the area of the smallest
    box that holds both. Between -1 and 1; unlike IoU it still tells how far apart two boxes are that do not meet."""
    iou = box_iou(a, b)
    lt = torch.maximum(a[:, None, :2], b[None, :, :2])
    rb = torch.minimum(a[:, None, 2:], b[None, :, 2:])
    wh = (rb - lt).clamp(min=0)
    inter = wh[..., 0] * wh[..., 1]
    union = box_area(a)[:, None] + box_area(b)[None, :] - inter
    clt = torch.minimum(a[:, None, :2], b[None, :, :2])
    crb = torch.maximum(a[:, None, 2:], b[None, :, 2:])
    cwh = (crb - clt).clamp(min=0)
    c = cwh[..., 0] * cwh[..., 1]
    return iou - (c - union) / c


def nms(boxes, scores, thr=0.5):
    """Greedy non-maximum suppression: take the box of highest score that is left, keep it, and throw away every box
    left whose IoU with it is above thr; repeat until no box is left. Return the indices of the kept boxes (a long
    tensor), highest score first. Compute box_iou of all pairs once."""
    order = scores.argsort(descending=True)
    iou = box_iou(boxes, boxes)
    alive = torch.ones(len(boxes), dtype=torch.bool)
    keep = []
    for i in order.tolist():
        if not alive[i]:
            continue
        keep.append(i)
        alive &= iou[i] <= thr
    return torch.tensor(keep, dtype=torch.long)


def classwise_nms(boxes, scores, classes, thr=0.5):
    """NMS within each class: a cat's box never removes a dog's. The usual trick: move the boxes of class c by
    c (1 + the largest coordinate of all the boxes) in both x and y, so that boxes of different classes never meet,
    and call nms once. Return the kept indices, highest score first."""
    if len(boxes) == 0:
        return torch.zeros(0, dtype=torch.long)
    shift = classes.to(boxes.dtype) * (boxes.max() + 1)
    return nms(boxes + shift[:, None], scores, thr)


def match(det, scores, gt, thr=0.5):
    """The detections det (N, 4) of ONE class in ONE image, with their scores, against the true boxes gt (M, 4) of
    that class there. Go through the detections from the highest score down; each takes, among the true boxes not
    yet taken, the one of largest IoU with it, if that IoU is at least thr: a true positive. Otherwise it is a false
    positive (a second detection of a box already found counts as false). Return a bool tensor (N,), in the order
    of det."""
    tp = torch.zeros(len(det), dtype=torch.bool)
    if len(det) == 0 or len(gt) == 0:
        return tp
    iou = box_iou(det, gt)
    taken = torch.zeros(len(gt), dtype=torch.bool)
    for i in scores.argsort(descending=True).tolist():
        cand = iou[i].masked_fill(taken, -1.0)
        j = int(cand.argmax())
        if cand[j] >= thr:
            tp[i] = True
            taken[j] = True
    return tp


def average_precision(tp, scores, n_gt, mode="all"):
    """tp: bool (N,), whether each detection (of one class, gathered over all the images) is a true positive; scores
    (N,); n_gt the number of true boxes. Sort by score, highest first (a stable sort); after each detection,
    recall = TP so far / n_gt and precision = TP so far / detections so far. Make precision non-increasing from the
    right (each value becomes the largest precision at that recall or beyond: the "envelope"). Then
    mode "all":  the area under the envelope, summed over the steps where recall grows (PASCAL VOC since 2010);
    mode "101":  the mean of the envelope at the recalls 0, 0.01, ..., 1, where the envelope at r is its value at
                 the first detection whose recall is at least r, and 0 if recall never reaches r (COCO).
    With n_gt = 0 return nan; with no detection return 0."""
    if n_gt == 0:
        return float("nan")
    if len(tp) == 0:
        return 0.0
    order = torch.argsort(scores, descending=True, stable=True)
    t = tp[order].double()
    ctp = t.cumsum(0)
    recall = ctp / n_gt
    precision = ctp / torch.arange(1, len(t) + 1, dtype=torch.float64)
    env = precision.flip(0).cummax(0).values.flip(0)
    if mode == "all":
        r = torch.cat([torch.zeros(1, dtype=torch.float64), recall])
        return float(((r[1:] - r[:-1]) * env).sum())
    pts = torch.linspace(0, 1, 101, dtype=torch.float64)
    idx = torch.searchsorted(recall, pts, side="left")
    vals = torch.where(idx < len(env), env[idx.clamp(max=len(env) - 1)], torch.zeros_like(pts))
    return float(vals.mean())


def giou_loss(pred, target):
    """pred and target (N, 4): the mean over i of 1 - GIoU(pred[i], target[i]) (pairs, not all against all). It is
    0 for a perfect box and grows smoothly as the boxes drift apart, even after they stop overlapping."""
    return (1 - giou(pred, target).diagonal()).mean()


def evaluate(dets, gts, num_classes, thresholds=(0.5,), mode="all"):
    """dets: a list over images of dicts with boxes (N, 4), scores (N,), labels (N,); gts: a list of dicts with boxes
    (M, 4), labels (M,). For each threshold and class: match within each image, gather over the images,
    average_precision. Returns a dict: "ap" (len(thresholds), num_classes) tensor (nan for a class with no true
    box), "map" the mean over both (ignoring nan), and "map50" the mean at threshold 0.5 if it is among them."""
    ap = torch.full((len(thresholds), num_classes), float("nan"), dtype=torch.float64)
    for ti, thr in enumerate(thresholds):
        for c in range(num_classes):
            tps, scs, n = [], [], 0
            for d, g in zip(dets, gts):
                dm, gm = d["labels"] == c, g["labels"] == c
                n += int(gm.sum())
                tps.append(match(d["boxes"][dm].float(), d["scores"][dm], g["boxes"][gm].float(), thr))
                scs.append(d["scores"][dm])
            ap[ti, c] = average_precision(torch.cat(tps), torch.cat(scs), n, mode) if n else float("nan")
    out = dict(ap=ap, map=float(ap[~ap.isnan()].mean()))
    if 0.5 in thresholds:
        row = ap[list(thresholds).index(0.5)]
        out["map50"] = float(row[~row.isnan()].mean())
    return out


COCO_THRESHOLDS = tuple(round(0.5 + 0.05 * i, 2) for i in range(10))
