"""mosaic_given.py: given. The solution of l03_geometry/mosaic.py (Lab 3), for the sessions that come after it.
Do not edit: tools/make_common.py writes this file from the lab's solution."""

# mosaic.py (Lab 3): pet mosaics, the data of the detection and instance-segmentation labs.
#
# A mosaic is a square canvas cut into 1 x 1, 2 x 2 or 3 x 3 cells of slightly different sizes; each cell shows a crop
# of one pet photograph that holds the whole pet, so that every pet on the canvas has an exact box and an exact mask
# (from its trimap). The augmentation of the same name (Bochkovskiy and others, YOLOv4, 2020) joins four training
# images in this way, so that each batch shows objects at many sizes and positions.
#
#     paste_tile(canvas, inst, img, mask, crop, cell, k)   draws the crop of img into the cell of the canvas, and the
#                                                          pet's mask into the instance map as number k; returns the
#                                                          pet's box on the canvas
#     make_mosaic(split, index, seed, size)                the mosaic number index of a split, the same every time
#     Mosaics(split, n, seed, size)                        n mosaics as a PyTorch Dataset
#     SPECIES_NAMES                                        the two classes: 0 cat, 1 dog
# A mosaic is a dict: image (3, S, S) uint8; boxes (n, 4) float32 (x0, y0, x1, y1); labels (n,) int64 (0 cat, 1 dog);
# breeds (n,) int64; inst (S, S) uint8: 0 background, k for the pixels of pet k (k = 1..n, the order of boxes), 255 for
# the border pixels of the trimaps, which are not classified; names: the source images.
import os
import sys

import numpy as np
import torch
import torch.nn.functional as F

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import cv  # noqa: E402

SPECIES_NAMES = ["cat", "dog"]
_pool = {}


def paste_tile(canvas, inst, img, mask, crop, cell, k):
    """canvas: (3, S, S) float, inst: (S, S) uint8, both changed in place. img: (3, H, W) float; mask: (H, W) int64 of
    0 background, 1 pet, cv.IGNORE border. crop = (x0, y0, x1, y1), floats, a box of img that holds the whole pet
    (it may reach past the image; outside the image counts as 0); cell = (x0, y0, x1, y1), whole numbers, on the canvas.
    The crop is stretched to fill the cell: a cell pixel centre (j + 0.5, i + 0.5) shows the point of img at
    x = cx0 + (j + 0.5 - X0) (cx1 - cx0) / (X1 - X0), and likewise for y. Sample img there bilinearly and mask by
    nearest neighbour, both with F.grid_sample (align_corners=False, padding_mode "zeros"; the grid in grid_sample's
    coordinates, -1 and +1 at the edges of img, as in step 3.3). Write the image into the cell; in inst, write k
    where the mask is 1, 255 where it is IGNORE, 0 elsewhere. Return the pet's box on the canvas: the box of the
    pixels that are not background in mask (the pet and its border), mapped by the same stretch, as a float tensor (4,).
    """
    X0, Y0, X1, Y1 = cell
    cx0, cy0, cx1, cy1 = crop
    _, H, W = img.shape
    j = torch.arange(X0, X1, dtype=torch.float64) + 0.5
    i = torch.arange(Y0, Y1, dtype=torch.float64) + 0.5
    x = cx0 + (j - X0) * (cx1 - cx0) / (X1 - X0)
    y = cy0 + (i - Y0) * (cy1 - cy0) / (Y1 - Y0)
    gy, gx = torch.meshgrid(2 * y / H - 1, 2 * x / W - 1, indexing="ij")
    grid = torch.stack([gx, gy], -1)[None].float()
    canvas[:, Y0:Y1, X0:X1] = F.grid_sample(img[None].float(), grid, mode="bilinear", align_corners=False)[0]
    m = F.grid_sample(mask[None, None].float(), grid, mode="nearest", align_corners=False)[0, 0]
    inst[Y0:Y1, X0:X1] = torch.where(m == 1, k, torch.where(m == cv.IGNORE, 255, 0)).to(torch.uint8)
    ys, xs = torch.nonzero(mask != 0, as_tuple=True)
    px0, py0, px1, py1 = xs.min().item(), ys.min().item(), xs.max().item() + 1, ys.max().item() + 1
    sx, sy = (X1 - X0) / (cx1 - cx0), (Y1 - Y0) / (cy1 - cy0)
    return torch.tensor([X0 + (px0 - cx0) * sx, Y0 + (py0 - cy0) * sy, X0 + (px1 - cx0) * sx, Y0 + (py1 - cy0) * sy])


def pool(split):
    """The images of a split that a mosaic may use: exactly one piece of pet in the trimap."""
    if split not in _pool:
        df = cv.pets(split)
        _pool[split] = df[df.pet_parts == 1].reset_index(drop=True)
    return _pool[split]


def cells(size, grid, rng):
    """The cells of a grid x grid mosaic: cut lines near the equal positions, moved at random."""
    if grid == 1:
        return [(0, 0, size, size)]
    jitter = size // (4 * grid)

    def cuts():
        inner = (int(round(size * t / grid)) + int(rng.integers(-jitter, jitter + 1)) for t in range(1, grid))
        return [0] + sorted(inner) + [size]

    xs = cuts()
    ys = cuts()
    return [(xs[c], ys[r], xs[c + 1], ys[r + 1]) for r in range(grid) for c in range(grid)]


def crop_around(pet, W, H, aspect, rng):
    """A random crop (x0, y0, x1, y1) of aspect width / height = aspect that holds the box pet = (x0, y0, x1, y1);
    as large as the image allows (at least 1.1 times the smallest such crop), placed at random."""
    pw, ph = pet[2] - pet[0], pet[3] - pet[1]
    w0 = max(pw, ph * aspect)
    fmax = max(1.1, min(W / w0, H * aspect / w0))
    w = w0 * rng.uniform(1.1, fmax) if fmax > 1.1 else w0 * 1.1
    h = w / aspect
    lo_x, hi_x = pet[2] - w, pet[0]                 # the left edge keeps the pet inside
    lo_y, hi_y = pet[3] - h, pet[1]
    a, b = max(lo_x, 0.0), min(hi_x, W - w)        # ... and the crop inside the image, when it can be
    x0 = rng.uniform(a, b) if a <= b else rng.uniform(lo_x, hi_x)
    a, b = max(lo_y, 0.0), min(hi_y, H - h)
    y0 = rng.uniform(a, b) if a <= b else rng.uniform(lo_y, hi_y)
    return (x0, y0, x0 + w, y0 + h)


def make_mosaic(split, index, seed=0, size=160, grids=(1, 2, 3), probs=(0.2, 0.5, 0.3)):
    """Mosaic number index of the split, drawn from np.random.default_rng([seed, index]): the same every time."""
    rng = np.random.default_rng([seed, index])
    df = pool(split)
    grid = int(rng.choice(grids, p=probs))
    canvas = torch.zeros(3, size, size)
    inst = torch.zeros(size, size, dtype=torch.uint8)
    boxes, labels, breeds, names = [], [], [], []
    for k, cell in enumerate(cells(size, grid, rng), start=1):
        row = df.iloc[int(rng.integers(len(df)))]
        img = cv.read_image(row["name"]).float() / 255
        mask = cv.read_mask(row["name"])
        aspect = (cell[2] - cell[0]) / (cell[3] - cell[1])
        crop = crop_around((row.pet_x0, row.pet_y0, row.pet_x1, row.pet_y1), row.width, row.height, aspect, rng)
        boxes.append(paste_tile(canvas, inst, img, mask, crop, cell, k))
        labels.append(0 if row.species == "cat" else 1)
        breeds.append(int(row.breed_id))
        names.append(row["name"])
    return dict(image=(canvas * 255).round().clamp(0, 255).to(torch.uint8), boxes=torch.stack(boxes).float(),
                labels=torch.tensor(labels), breeds=torch.tensor(breeds), inst=inst, names=names)


class Mosaics(torch.utils.data.Dataset):
    """n mosaics of a split: item k is make_mosaic(split, k, seed, size). A new seed gives new mosaics (for training,
    one seed per epoch); validation and test use their fixed seeds."""

    def __init__(self, split, n, seed=0, size=160):
        self.split, self.n, self.seed, self.size = split, n, seed, size

    def __len__(self):
        return self.n

    def __getitem__(self, k):
        return make_mosaic(self.split, k, self.seed, self.size)


def collate(items):
    """A batch of mosaics: the images stacked; boxes, labels and the rest kept as lists (their lengths differ)."""
    return dict(image=torch.stack([d["image"] for d in items]), boxes=[d["boxes"] for d in items],
                labels=[d["labels"] for d in items], breeds=[d["breeds"] for d in items],
                inst=torch.stack([d["inst"] for d in items]), names=[d["names"] for d in items])
