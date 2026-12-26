"""instances.py (Lab 12): a mask for each detected object.

    mask_targets(inst, ids, boxes, M)     the M x M target of each instance inside its box, and where it is known
    MaskHead()                            box -> RoI Align on a stride-4 feature map -> four convolutions ->
                                          upsampling -> an M x M mask (one for every class: "class-agnostic")
    paste_masks(logits, boxes, H, W)      each M x M mask stretched back over its box in an H x W image
    mask_iou(a, b, valid)                 the IoU of every mask of a with every mask of b, on the valid pixels
    pq_counts(pred, pcls, gt, gcls, K)    what panoptic quality needs from one image: the IoU of each matched pair,
                                          and the true positives, false positives and false negatives of each class
    pq(counts)                            panoptic quality PQ = SQ x RQ from the counts of many images
inst maps: (H, W) uint8 or int, 0 nothing (background), k = 1, 2, ... the pixels of object k, 255 not labelled.
"""
import torch
import torch.nn.functional as F
import torchvision.ops as ops
from torch import nn

M = 28


def mask_targets(inst, ids, boxes, size=M):
    """inst (H, W); ids (n,) the instance numbers; boxes (n, 4) their boxes in pixels. For instance k in box b: the
    fraction of pet-k pixels around each point of a size x size grid inside b, read by ops.roi_align of the float map
    (inst == k) (output size, spatial_scale 1, sampling_ratio 2, aligned=True); and in the same way the fraction of
    labelled pixels, 1 - roi_align of (inst == 255). Return (target, known), both (n, size, size) float in [0, 1]."""
    # TODO 12.1: Mask targets by RoI Align
    raise NotImplementedError("TODO 12.1")


class MaskHead(nn.Module):
    """The mask branch: 14 x 14 RoI Align features (64 channels at stride 4), four 3 x 3 convolutions with ReLU, a
    transposed convolution (kernel 2, stride 2) to 28 x 28 with ReLU, and a 1 x 1 convolution to one score map."""

    def __init__(self, cin=64, width=64):
        super().__init__()
        layers = []
        for i in range(4):
            layers += [nn.Conv2d(cin if i == 0 else width, width, 3, padding=1), nn.ReLU(inplace=True)]
        self.convs = nn.Sequential(*layers)
        self.up = nn.Sequential(nn.ConvTranspose2d(width, width, 2, 2), nn.ReLU(inplace=True))
        self.out = nn.Conv2d(width, 1, 1)

    def forward(self, feat, boxes):
        """feat: (N, 64, H/4, W/4), the neck of the detector; boxes: a list of N tensors (n_i, 4) in input pixels.
        Read a 14 x 14 grid for every box with ops.roi_align(feat, boxes, 14, spatial_scale=1/4, sampling_ratio=2,
        aligned=True) (it takes the list as it is: the boxes of image i read feat[i]), then convs, up, out. Return the
        scores (sum n_i, 28, 28), in the order of the boxes."""
        # TODO 12.2: A mask head prompted by boxes
        raise NotImplementedError("TODO 12.2")


def paste_masks(logits, boxes, H, W):
    """logits (n, m, m); boxes (n, 4). For each box, the probability (sigmoid) of each image pixel inside the box, read
    from its m x m mask stretched over the box: pixel centre (j + 0.5, i + 0.5) is at grid_sample's x = 2 (j + 0.5 -
    x0) / (x1 - x0) - 1 (likewise y), sampled bilinearly (F.grid_sample, align_corners=False, padding "border"); 0
    outside the box (where the centre is not in [x0, x1) x [y0, y1)). Return (n, H, W) probabilities."""
    # TODO 12.3: Pasting masks back
    raise NotImplementedError("TODO 12.3")


def mask_iou(a, b, valid=None):
    """a (n, H, W) and b (m, H, W) bool masks; valid (H, W) bool, the pixels that count (all if None). Return (n, m):
    |a_i and b_j| / |a_i or b_j| over the valid pixels (0 when the union is empty). Flatten the masks and use one
    matrix product for all the intersections."""
    # TODO 12.4: Mask IoU
    raise NotImplementedError("TODO 12.4")


def pq_counts(pred, pcls, gt, gcls, num_classes, void=255):
    """One image. pred, gt: (H, W) maps of segment numbers (0 = background, which here is no segment; void pixels in
    gt are left out of everything); pcls, gcls: dicts {segment number: class}. For each class, a predicted and a
    true segment of that class match if their IoU (on the non-void pixels) is above 0.5 (then the match is unique).
    Return (iou_sum, tp, fp, fn), each a float tensor (num_classes,)."""
    # TODO 12.5: Panoptic counts
    raise NotImplementedError("TODO 12.5")


def pq(counts):
    """counts: a list of pq_counts results. Per class: SQ = iou_sum / tp, RQ = tp / (tp + fp / 2 + fn / 2), PQ = SQ RQ;
    returns dict(pq, sq, rq) of the means over the classes that occur, and the per-class tensors."""
    iou_sum, tp, fp, fn = (torch.stack(x).sum(0) for x in zip(*counts))
    sq = iou_sum / tp.clamp(min=1)
    rq = tp / (tp + fp / 2 + fn / 2).clamp(min=1e-9)
    p = sq * rq
    seen = (tp + fp + fn) > 0
    return dict(pq=p[seen].mean().item(), sq=sq[seen].mean().item(), rq=rq[seen].mean().item(), per_class=p)


def to_segments(probs, scores, labels, thr=0.5):
    """Detections with pasted masks -> one panoptic map: going from the highest score down, each detection takes the
    pixels where its probability is above thr that no earlier detection took. Returns (map, {k: class})."""
    H, W = probs.shape[-2:]
    seg = torch.zeros(H, W, dtype=torch.long)
    cls = {}
    for k, i in enumerate(scores.argsort(descending=True).tolist(), start=1):
        free = (probs[i] > thr) & (seg == 0)
        if free.any():
            seg[free] = k
            cls[k] = int(labels[i])
    return seg, cls
