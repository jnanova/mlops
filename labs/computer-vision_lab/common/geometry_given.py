"""geometry_given.py: given. The solution of l03_geometry/geometry.py (Lab 3), for the sessions that come after it.
Do not edit: tools/make_common.py writes this file from the lab's solution."""

# geometry.py (Lab 3): geometric transformations of an image together with its labels (boxes and masks), the heart
# of data augmentation for detection and segmentation.
#
# Coordinates. x runs to the right and y down, in units of pixels, measured from the top-left CORNER of the image:
# pixel (row i, column j) covers x in [j, j + 1) and y in [i, i + 1), and its centre is (j + 0.5, i + 0.5). An image
# W pixels wide spans x in [0, W]. A box is (x0, y0, x1, y1) in these coordinates (the "XYXY" format of torchvision).
#
#     affine_matrix(angle, scale, tx, ty, centre)   the 3 x 3 matrix: rotate (counter-clockwise on the screen, in
#                                                   degrees) and scale about centre, then move by (tx, ty)
#     apply_points(M, pts)                          points (N, 2) through M
#     warp(img, M, size)                            the transformed image, by backward mapping and bilinear sampling
#     sampling_grid(M, in_size, size)               the same mapping as a grid for F.grid_sample
#     transform_boxes(boxes, M)                     each box's four corners through M, and the box around them
#     clip_boxes(boxes, W, H, min_area_frac)        boxes cut to the image; those left too small are dropped
#     hflip(img, boxes, mask)                       a mirror image left to right, with its boxes and mask
#     resized_crop(img, boxes, mask, crop, size)    a crop resized to size: bilinear for the image, nearest for the mask
#     random_augment(img, boxes, mask, g)           a random resized crop, a random flip and a random change of
#                                                   brightness and contrast, the labels moved with the image
# Images are float tensors (C, H, W); masks are int64 tensors (H, W) of class numbers; boxes are float tensors (N, 4).
import math

import torch
import torch.nn.functional as F


def affine_matrix(angle=0.0, scale=1.0, tx=0.0, ty=0.0, centre=(0.0, 0.0)):
    """The 3 x 3 matrix (float64) of: move centre to the origin; rotate by angle degrees counter-clockwise AS SEEN
    ON THE SCREEN (with y pointing down, that is (x, y) -> (x cos a + y sin a, -x sin a + y cos a)); scale by scale;
    move the origin back to centre; then move by (tx, ty). Build it as a product of the five matrices."""
    cx, cy = centre
    a = math.radians(angle)
    c, s = math.cos(a), math.sin(a)

    def T(x, y):
        return torch.tensor([[1.0, 0.0, x], [0.0, 1.0, y], [0.0, 0.0, 1.0]], dtype=torch.float64)

    R = torch.tensor([[c, s, 0.0], [-s, c, 0.0], [0.0, 0.0, 1.0]], dtype=torch.float64)
    S = torch.diag(torch.tensor([scale, scale, 1.0], dtype=torch.float64))
    return T(tx, ty) @ T(cx, cy) @ S @ R @ T(-cx, -cy)


def apply_points(M, pts):
    """pts: (N, 2) of (x, y). Return M applied to each, (N, 2) (in homogeneous coordinates: append 1, multiply,
    divide by the last number, which stays 1 for an affine matrix)."""
    pts = torch.as_tensor(pts, dtype=torch.float64)
    h = torch.cat([pts, torch.ones(len(pts), 1, dtype=torch.float64)], 1) @ M.T.to(torch.float64)
    return h[:, :2] / h[:, 2:]


def warp(img, M, size):
    """img: (C, H, W) float; M maps a point of img to a point of the output; size = (H_out, W_out). For each output
    pixel centre p = (j + 0.5, i + 0.5), find q = M^-1 p in img and take the bilinear mix of the four pixels whose
    centres surround q (weights from the distances to them); a pixel outside img counts as 0. Vectorised: gather the
    four neighbours of every output pixel at once."""
    C, H, W = img.shape
    Ho, Wo = size
    ys, xs = torch.meshgrid(torch.arange(Ho, dtype=torch.float64) + 0.5, torch.arange(Wo, dtype=torch.float64) + 0.5,
                            indexing="ij")
    q = apply_points(torch.linalg.inv(M), torch.stack([xs.ravel(), ys.ravel()], 1))
    u, v = q[:, 0] - 0.5, q[:, 1] - 0.5                 # in units of pixel centres
    x0, y0 = torch.floor(u), torch.floor(v)
    fx, fy = u - x0, v - y0
    out = torch.zeros(C, Ho * Wo, dtype=img.dtype)
    for dx, dy, wgt in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
        xi, yi = (x0 + dx).long(), (y0 + dy).long()
        inside = (xi >= 0) & (xi < W) & (yi >= 0) & (yi < H)
        vals = img[:, yi.clamp(0, H - 1), xi.clamp(0, W - 1)]
        out += vals * (wgt * inside).to(img.dtype)
    return out.view(C, Ho, Wo)


def sampling_grid(M, in_size, size):
    """The grid that makes F.grid_sample(img[None], grid, align_corners=False) do what warp does: shape
    (1, H_out, W_out, 2), holding for each output pixel the point q = M^-1 p of the input in grid_sample's
    coordinates, where x = -1 is the left EDGE of the input and +1 its right edge (and likewise y)."""
    H, W = in_size
    Ho, Wo = size
    ys, xs = torch.meshgrid(torch.arange(Ho, dtype=torch.float64) + 0.5, torch.arange(Wo, dtype=torch.float64) + 0.5,
                            indexing="ij")
    q = apply_points(torch.linalg.inv(M), torch.stack([xs.ravel(), ys.ravel()], 1))
    gx = 2 * q[:, 0] / W - 1
    gy = 2 * q[:, 1] / H - 1
    return torch.stack([gx, gy], 1).view(1, Ho, Wo, 2)


def transform_boxes(boxes, M):
    """boxes (N, 4): send the four corners of each box through M and return the smallest box (N, 4) around them.
    (After a rotation this box is larger than the object: the price of keeping boxes upright.)"""
    b = torch.as_tensor(boxes, dtype=torch.float64).view(-1, 4)
    x0, y0, x1, y1 = b.unbind(1)
    corners = torch.stack([torch.stack([x0, y0], 1), torch.stack([x1, y0], 1), torch.stack([x0, y1], 1),
                           torch.stack([x1, y1], 1)], 1)           # (N, 4, 2)
    p = apply_points(M, corners.view(-1, 2)).view(-1, 4, 2)
    return torch.cat([p.min(1).values, p.max(1).values], 1)


def clip_boxes(boxes, W, H, min_area_frac=0.25):
    """Cut each box to the image [0, W] x [0, H]. Keep a box if what is left has at least min_area_frac of its area
    before the cut and is at least 1 pixel wide and high. Return (the kept boxes, cut, as (K, 4); a bool tensor (N,)
    saying which were kept)."""
    b = torch.as_tensor(boxes, dtype=torch.float64).view(-1, 4)
    area = (b[:, 2] - b[:, 0]).clamp(min=0) * (b[:, 3] - b[:, 1]).clamp(min=0)
    c = torch.stack([b[:, 0].clamp(0, W), b[:, 1].clamp(0, H), b[:, 2].clamp(0, W), b[:, 3].clamp(0, H)], 1)
    w, h = c[:, 2] - c[:, 0], c[:, 3] - c[:, 1]
    keep = (w >= 1) & (h >= 1) & (w * h >= min_area_frac * area)
    return c[keep], keep


def hflip(img, boxes, mask):
    """Mirror left to right: the image and the mask flipped along their last dimension; a box (x0, y0, x1, y1)
    becomes (W - x1, y0, W - x0, y1). Return (img, boxes, mask)."""
    W = img.shape[-1]
    b = torch.as_tensor(boxes, dtype=torch.float64).view(-1, 4)
    nb = torch.stack([W - b[:, 2], b[:, 1], W - b[:, 0], b[:, 3]], 1)
    return img.flip(-1), nb, mask.flip(-1)


def resized_crop(img, boxes, mask, crop, size):
    """crop = (top, left, height, width) in whole pixels, inside the image; size = (H_out, W_out). The image: the
    crop, resized to size with F.interpolate (bilinear, align_corners=False, antialias=True). The mask: the crop,
    resized by nearest neighbour (F.interpolate mode "nearest-exact"), never blended. A box: moved by (-left, -top),
    scaled by (W_out / width, H_out / height), then clip_boxes to the output (default min_area_frac). Return
    (img, boxes, mask, keep) with keep from clip_boxes."""
    top, left, h, w = crop
    Ho, Wo = size
    im = img[:, top:top + h, left:left + w]
    im = F.interpolate(im[None].float(), size=(Ho, Wo), mode="bilinear", align_corners=False, antialias=True)[0]
    m = mask[top:top + h, left:left + w]
    m = F.interpolate(m[None, None].float(), size=(Ho, Wo), mode="nearest-exact")[0, 0].long()
    b = torch.as_tensor(boxes, dtype=torch.float64).view(-1, 4)
    sx, sy = Wo / w, Ho / h
    nb = torch.stack([(b[:, 0] - left) * sx, (b[:, 1] - top) * sy, (b[:, 2] - left) * sx, (b[:, 3] - top) * sy], 1)
    nb, keep = clip_boxes(nb, Wo, Ho)
    return im.to(img.dtype), nb, m, keep


def random_crop_params(H, W, g, scale=(0.4, 1.0), ratio=(3 / 4, 4 / 3)):
    """(top, left, height, width) of a random crop: area a fraction U(scale) of the image, aspect (width / height)
    log-uniform in ratio, cut down to fit, position uniform. g is a torch.Generator."""
    area = H * W * torch.empty(1).uniform_(*scale, generator=g).item()
    r = math.exp(torch.empty(1).uniform_(math.log(ratio[0]), math.log(ratio[1]), generator=g).item())
    w = min(W, max(1, round(math.sqrt(area * r))))
    h = min(H, max(1, round(math.sqrt(area / r))))
    top = int(torch.randint(0, H - h + 1, (1,), generator=g))
    left = int(torch.randint(0, W - w + 1, (1,), generator=g))
    return top, left, h, w


def random_augment(img, boxes, mask, g, size=(128, 128)):
    """One random augmentation of an image (C, H, W) float in [0, 1] with its boxes and mask, drawn from g in this
    order: crop = random_crop_params(H, W, g); resized_crop to size; then a flip if torch.rand(1, generator=g) < 0.5;
    then brightness b ~ U(-0.2, 0.2) and contrast c ~ U(0.7, 1.3) (each torch.empty(1).uniform_(..., generator=g)),
    applied as ((x - 0.5) c + 0.5 + b) clipped to [0, 1] (the point operations of Lab 1; the labels do not change).
    Return (img, boxes, mask, keep)."""
    C, H, W = img.shape
    crop = random_crop_params(H, W, g)
    im, b, m, keep = resized_crop(img, boxes, mask, crop, size)
    if torch.rand(1, generator=g).item() < 0.5:
        im, b, m = hflip(im, b, m)
    bright = torch.empty(1).uniform_(-0.2, 0.2, generator=g).item()
    contrast = torch.empty(1).uniform_(0.7, 1.3, generator=g).item()
    im = ((im - 0.5) * contrast + 0.5 + bright).clamp(0, 1)
    return im, b, m, keep
