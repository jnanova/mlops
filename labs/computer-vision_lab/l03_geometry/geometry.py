"""geometry.py (Lab 3): geometric transformations of an image together with its labels (boxes and masks), the heart
of data augmentation for detection and segmentation.

Coordinates. x runs to the right and y down, in units of pixels, measured from the top-left CORNER of the image:
pixel (row i, column j) covers x in [j, j + 1) and y in [i, i + 1), and its centre is (j + 0.5, i + 0.5). An image
W pixels wide spans x in [0, W]. A box is (x0, y0, x1, y1) in these coordinates (the "XYXY" format of torchvision).

    affine_matrix(angle, scale, tx, ty, centre)   the 3 x 3 matrix: rotate (counter-clockwise on the screen, in
                                                  degrees) and scale about centre, then move by (tx, ty)
    apply_points(M, pts)                          points (N, 2) through M
    warp(img, M, size)                            the transformed image, by backward mapping and bilinear sampling
    sampling_grid(M, in_size, size)               the same mapping as a grid for F.grid_sample
    transform_boxes(boxes, M)                     each box's four corners through M, and the box around them
    clip_boxes(boxes, W, H, min_area_frac)        boxes cut to the image; those left too small are dropped
    hflip(img, boxes, mask)                       a mirror image left to right, with its boxes and mask
    resized_crop(img, boxes, mask, crop, size)    a crop resized to size: bilinear for the image, nearest for the mask
    random_augment(img, boxes, mask, g)           a random resized crop, a random flip and a random change of
                                                  brightness and contrast, the labels moved with the image
Images are float tensors (C, H, W); masks are int64 tensors (H, W) of class numbers; boxes are float tensors (N, 4).
"""
import math

import torch
import torch.nn.functional as F


def affine_matrix(angle=0.0, scale=1.0, tx=0.0, ty=0.0, centre=(0.0, 0.0)):
    """The 3 x 3 matrix (float64) of: move centre to the origin; rotate by angle degrees counter-clockwise AS SEEN
    ON THE SCREEN (with y pointing down, that is (x, y) -> (x cos a + y sin a, -x sin a + y cos a)); scale by scale;
    move the origin back to centre; then move by (tx, ty). Build it as a product of the five matrices."""
    # TODO 3.1: An affine matrix from its parts
    raise NotImplementedError("TODO 3.1")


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
    # TODO 3.2: Backward warping with bilinear sampling
    raise NotImplementedError("TODO 3.2")


def sampling_grid(M, in_size, size):
    """The grid that makes F.grid_sample(img[None], grid, align_corners=False) do what warp does: shape
    (1, H_out, W_out, 2), holding for each output pixel the point q = M^-1 p of the input in grid_sample's
    coordinates, where x = -1 is the left EDGE of the input and +1 its right edge (and likewise y)."""
    # TODO 3.3: The same warp by grid_sample
    raise NotImplementedError("TODO 3.3")


def transform_boxes(boxes, M):
    """boxes (N, 4): send the four corners of each box through M and return the smallest box (N, 4) around them.
    (After a rotation this box is larger than the object: the price of keeping boxes upright.)"""
    # TODO 3.4: Boxes through a transformation
    raise NotImplementedError("TODO 3.4")


def clip_boxes(boxes, W, H, min_area_frac=0.25):
    """Cut each box to the image [0, W] x [0, H]. Keep a box if what is left has at least min_area_frac of its area
    before the cut and is at least 1 pixel wide and high. Return (the kept boxes, cut, as (K, 4); a bool tensor (N,)
    saying which were kept)."""
    # TODO 3.5: Cutting boxes to the image
    raise NotImplementedError("TODO 3.5")


def hflip(img, boxes, mask):
    """Mirror left to right: the image and the mask flipped along their last dimension; a box (x0, y0, x1, y1)
    becomes (W - x1, y0, W - x0, y1). Return (img, boxes, mask)."""
    # TODO 3.6: A flip with its labels
    raise NotImplementedError("TODO 3.6")


def resized_crop(img, boxes, mask, crop, size):
    """crop = (top, left, height, width) in whole pixels, inside the image; size = (H_out, W_out). The image: the
    crop, resized to size with F.interpolate (bilinear, align_corners=False, antialias=True). The mask: the crop,
    resized by nearest neighbour (F.interpolate mode "nearest-exact"), never blended. A box: moved by (-left, -top),
    scaled by (W_out / width, H_out / height), then clip_boxes to the output (default min_area_frac). Return
    (img, boxes, mask, keep) with keep from clip_boxes."""
    # TODO 3.7: A resized crop with its labels
    raise NotImplementedError("TODO 3.7")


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
    # TODO 3.8: A joint random augmentation
    raise NotImplementedError("TODO 3.8")
