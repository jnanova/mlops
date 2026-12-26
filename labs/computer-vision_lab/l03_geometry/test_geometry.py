"""Tests of geometry.py (Lab 3). Run: make test (or python3 test_geometry.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402
from torchvision import tv_tensors  # noqa: E402
from torchvision.transforms.v2 import functional as TF  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import geometry as G  # noqa: E402

torch.manual_seed(3)

# 3.1
M = G.affine_matrix(90, 1.0, 0, 0, (0, 0))
p = G.apply_points(M, [[1.0, 0.0]])
check(torch.allclose(p, torch.tensor([[0.0, -1.0]], dtype=torch.float64), atol=1e-12),
      "a quarter turn counter-clockwise on the screen sends (1, 0) to (0, -1): right becomes up")
M = G.affine_matrix(30, 2.0, 5, -3, (10, 20))
check(torch.allclose(G.apply_points(M, [[10.0, 20.0]]), torch.tensor([[15.0, 17.0]], dtype=torch.float64)),
      "the centre stays put, then moves by (tx, ty)")
d = G.apply_points(M, [[11.0, 20.0]]) - G.apply_points(M, [[10.0, 20.0]])
check(abs(d.norm().item() - 2.0) < 1e-12, "lengths are scaled by 2")
check(M.dtype == torch.float64 and M.shape == (3, 3) and torch.allclose(M[2], torch.tensor([0.0, 0, 1],
      dtype=torch.float64)), "a 3 x 3 affine matrix")

# 3.2, 3.3
img = torch.rand(3, 17, 23, dtype=torch.float64)
check(torch.allclose(G.warp(img, torch.eye(3, dtype=torch.float64), (17, 23)), img), "the identity gives the image")
Mt = G.affine_matrix(0, 1.0, 2.0, 0.0)
w = G.warp(img, Mt, (17, 23))
check(torch.allclose(w[:, :, 2:], img[:, :, :-2]) and w[:, :, :2].abs().max() == 0, "a shift by 2 pixels")
M = G.affine_matrix(25, 1.3, 1.5, -2.0, (11.5, 8.5))
w = G.warp(img, M, (20, 26))
grid = G.sampling_grid(M, (17, 23), (20, 26))
check_eq(tuple(grid.shape), (1, 20, 26, 2), "one grid point per output pixel")
ref = F.grid_sample(img[None], grid, mode="bilinear", padding_mode="zeros", align_corners=False)[0]
check(torch.allclose(w, ref, atol=1e-12), "warp equals F.grid_sample with the grid of sampling_grid")

# 3.4
M = G.affine_matrix(30, 1.0, 0, 0, (100, 50))
b = G.transform_boxes(torch.tensor([[80.0, 40.0, 110.0, 70.0]]), M)
tv = TF.rotate(tv_tensors.BoundingBoxes([[80.0, 40.0, 110.0, 70.0]], format="XYXY", canvas_size=(100, 200)), 30.0)
check(torch.allclose(b.float(), tv.as_subclass(torch.Tensor), atol=1e-4),
      "a rotation by 30 degrees about the centre gives torchvision's box")
check(G.transform_boxes(torch.tensor([[0.0, 0, 4, 2]]), G.affine_matrix(0, 3.0)).tolist() == [[0.0, 0, 12, 6]],
      "scaling by 3 about the origin")

# 3.5
c, keep = G.clip_boxes(torch.tensor([[-10.0, 5, 30, 25], [80, 80, 120, 120], [-50, 0, 2, 10], [10, 10, 10, 20]]),
                       100, 100)
check_eq(keep.tolist(), [True, True, False, False], "kept: 75% and 25% inside; dropped: 4% inside, zero width")
check(torch.allclose(c, torch.tensor([[0.0, 5, 30, 25], [80, 80, 100, 100]], dtype=torch.float64)), "cut to the image")

# 3.6
im = torch.arange(12.0).view(1, 3, 4)
mk = torch.tensor([[0, 0, 1, 1], [0, 0, 1, 1], [0, 0, 0, 0]])
fi, fb, fm = G.hflip(im, torch.tensor([[2.0, 0, 4, 2]]), mk)
check(torch.equal(fi[0, 0], torch.tensor([3.0, 2, 1, 0])) and torch.equal(fm[0], torch.tensor([1, 1, 0, 0])),
      "image and mask mirrored")
check_eq(fb.tolist(), [[0.0, 0, 2, 2]], "the box mirrored with them")
tb = TF.horizontal_flip(tv_tensors.BoundingBoxes([[10.0, 20, 50, 60]], format="XYXY", canvas_size=(100, 200)))
check(torch.allclose(G.hflip(torch.zeros(3, 100, 200), torch.tensor([[10.0, 20, 50, 60]]),
                             torch.zeros(100, 200, dtype=torch.long))[1].float(), tb.as_subclass(torch.Tensor)),
      "equal to torchvision's flip of boxes")

# 3.7
img = torch.rand(3, 100, 200)
mask = torch.zeros(100, 200, dtype=torch.long)
mask[20:60, 10:50] = 1
mask[30:35, 30:35] = 255
boxes = torch.tensor([[10.0, 20, 50, 60], [150, 5, 199, 40]])
ri, rb, rm, keep = G.resized_crop(img, boxes, mask, (10, 5, 50, 100), (25, 50))
check_eq(tuple(ri.shape), (3, 25, 50), "the image at the new size")
tvb = TF.resized_crop(tv_tensors.BoundingBoxes(boxes, format="XYXY", canvas_size=(100, 200)), 10, 5, 50, 100, [25, 50])
check(keep.tolist() == [True, False] and torch.allclose(rb.float(), tvb.as_subclass(torch.Tensor)[:1]),
      "the first box as torchvision moves it; the second is outside the crop and dropped")
check(set(rm.unique().tolist()) <= {0, 1, 255}, "the mask keeps only its labels: nothing blended")
tvm = TF.resized_crop(tv_tensors.Mask(mask), 10, 5, 50, 100, [25, 50])
check((rm == tvm.as_subclass(torch.Tensor)).float().mean() > 0.95,
      "the mask agrees with torchvision's crop, apart from a few pixels on its edges (torchvision's masks use mode "
      "'nearest', which leans to the top-left; 'nearest-exact' is centred)")
tvi = TF.resized_crop(tv_tensors.Image(img), 10, 5, 50, 100, [25, 50], antialias=True)
check((ri - tvi.as_subclass(torch.Tensor)).abs().max() < 1e-5, "the image equals torchvision's resized crop")

# 3.8
g = torch.Generator().manual_seed(0)
ai, ab, am, keep = G.random_augment(img, boxes, mask, g)
check(tuple(ai.shape) == (3, 128, 128) and tuple(am.shape) == (128, 128), "the size asked for")
check(ai.min() >= 0 and ai.max() <= 1, "values stay in [0, 1]")
g1, g2 = torch.Generator().manual_seed(5), torch.Generator().manual_seed(5)
check(torch.equal(G.random_augment(img, boxes, mask, g1)[0], G.random_augment(img, boxes, mask, g2)[0]),
      "the same generator state gives the same augmentation")
ok = True
for s in range(20):
    gg = torch.Generator().manual_seed(s)
    _, bb, mm, kk = G.random_augment(img, boxes[:1], mask, gg)
    if kk[0] and (mm == 1).any():
        ys, xs = torch.nonzero(mm != 0, as_tuple=True)
        ok &= xs.min().item() >= bb[0, 0] - 1.01 and xs.max().item() + 1 <= bb[0, 2] + 1.01
        ok &= ys.min().item() >= bb[0, 1] - 1.01 and ys.max().item() + 1 <= bb[0, 3] + 1.01
check(ok, "after 20 random augmentations the box still holds the mask (to within a pixel)")

report("test_geometry")
