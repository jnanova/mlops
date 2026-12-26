"""show_geometry.py (Lab 3): a rotation done three ways (your warp, grid_sample, torchvision); why a box grows when
the image turns; why a mask is resized by nearest neighbour; random augmentations of one photograph with its box and
mask; the same flip and crop done by torchvision's transforms v2; and the pet mosaics of the detection labs."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402

import cv  # noqa: E402
import geometry as G  # noqa: E402
import labplot  # noqa: E402
import mosaic as Mo  # noqa: E402

labplot.setup()
torch.set_num_threads(min(4, torch.get_num_threads()))


def draw_box(ax, b, colour="#D55E00", style="-", lw=1.8, label=None):
    x0, y0, x1, y1 = [float(v) for v in b]
    ax.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, edgecolor=colour, linestyle=style, lw=lw))
    if label:
        ax.text(x0 + 1, y0 + 1, label, fontsize=7, color="white", va="top",
                bbox=dict(facecolor=colour, edgecolor="none", pad=1.0))


def show_mask(ax, img, mask, alpha=0.45):
    """The image with the pet pixels tinted and the border pixels (ignored) in white."""
    rgb = img.permute(1, 2, 0).numpy().copy()
    m = mask.numpy()
    rgb[m == 1] = (1 - alpha) * rgb[m == 1] + alpha * np.array([0.0, 0.45, 0.70])
    rgb[m == cv.IGNORE] = 1.0
    ax.imshow(rgb)


def pet_box(row):
    return torch.tensor([[row.pet_x0, row.pet_y0, row.pet_x1, row.pet_y1]], dtype=torch.float64)


# 1. One rotation, three ways
name = "samoyed_102"
row = cv.pets().set_index("name").loc[name]
img = cv.read_image(name).double() / 255
C, H, W = img.shape
M = G.affine_matrix(angle=30, centre=(W / 2, H / 2))
print("the matrix that turns %s (%d x %d) by 30 degrees about its centre (%.0f, %.0f):" % (name, W, H, W / 2, H / 2))
print(np.array2string(M.numpy(), precision=3, suppress_small=True))
corners = torch.tensor([[0.0, 0.0], [W, 0.0], [0.0, H], [W, H]])
print("where the four corners of the image go:")
for p, q in zip(corners.tolist(), G.apply_points(M, corners).tolist()):
    print("  (%5.1f, %5.1f) -> (%6.1f, %6.1f)" % (p[0], p[1], q[0], q[1]))
ours = G.warp(img, M, (H, W))
gs = F.grid_sample(img[None], G.sampling_grid(M, (H, W), (H, W)), mode="bilinear", align_corners=False)[0]
import torchvision.transforms.v2.functional as TF  # noqa: E402
tv = TF.rotate(img, 30.0, interpolation=TF.InterpolationMode.BILINEAR)
inner = (slice(None), slice(10, H - 10), slice(10, W - 10))
print("your warp against grid_sample: largest difference %.1e over the whole image" % (ours - gs).abs().max())
print("your warp against torchvision's rotate (positive angle = counter-clockwise): largest difference %.1e "
      "away from the edges" % (ours[inner] - tv[inner]).abs().max())

# 2. A box through the rotation
box = pet_box(row)
mask = cv.read_mask(name)
rot_box = G.transform_boxes(box, M)
rot_mask = F.grid_sample(mask[None, None].double(), G.sampling_grid(M, (H, W), (H, W)), mode="nearest",
                         align_corners=False)[0, 0].long()        # nearest neighbour: classes are never blended
ys, xs = torch.nonzero(rot_mask != 0, as_tuple=True)              # the pet and its border, as for the original box
tight = torch.tensor([xs.min(), ys.min(), xs.max() + 1, ys.max() + 1], dtype=torch.float64)
area = lambda b: float((b[2] - b[0]) * (b[3] - b[1]))  # noqa: E731
print("\nthe pet's box before turning: %s, area %.0f" % ([round(v, 1) for v in box[0].tolist()], area(box[0])))
print("the box around the turned corners: %s, area %.0f" % ([round(v, 1) for v in rot_box[0].tolist()],
                                                           area(rot_box[0])))
print("the tight box around the turned pet's pixels: %s, area %.0f (the corner box is %.0f%% larger)"
      % (tight.tolist(), area(tight), 100 * (area(rot_box[0]) / area(tight) - 1)))
fig, axs = plt.subplots(1, 3, figsize=(8.4, 2.5))
axs[0].imshow(img.permute(1, 2, 0).numpy())
draw_box(axs[0], box[0])
axs[0].set_title("the photograph and its box", fontsize=9)
axs[1].imshow(ours.permute(1, 2, 0).clamp(0, 1).numpy())
draw_box(axs[1], rot_box[0])
draw_box(axs[1], tight, colour="#0072B2", style="--")
axs[1].set_title("turned 30 degrees: corner box (solid),\ntight box (dashed)", fontsize=9)
show = np.ones((H, W, 3))
show[rot_mask.numpy() == 1] = (0.0, 0.45, 0.70)
show[rot_mask.numpy() == cv.IGNORE] = 0.0
axs[2].imshow(show)
draw_box(axs[2], rot_box[0])
draw_box(axs[2], tight, colour="#0072B2", style="--")
axs[2].set_title("the turned mask (nearest neighbour)\nwith the same two boxes", fontsize=9)
for ax in axs:
    ax.set_xlim(0, W)
    ax.set_ylim(H, 0)
    ax.axis("off")
print(labplot.save(fig, "lab03_rotate"))

# 3. Masks are resized by nearest neighbour
small = (H // 3, W // 3)
bil = F.interpolate(mask[None, None].float(), size=small, mode="bilinear", align_corners=False)[0, 0]
near = F.interpolate(mask[None, None].float(), size=small, mode="nearest-exact")[0, 0]
odd = ~torch.isin(bil, torch.tensor([0.0, 1.0, 255.0]))
print("\nthe mask of %s made %d x %d: bilinear gives %d pixels (%.1f%%) whose values are no class at all "
      "(between 1 and 255 the border value mixes with the pet); nearest neighbour gives only the values %s"
      % (name, small[1], small[0], odd.sum(), 100 * odd.float().mean(), sorted(set(near.unique().int().tolist()))))

# 4. Random augmentations with their labels
g = torch.Generator().manual_seed(3)
fimg = img.float()
fig, axs = plt.subplots(2, 4, figsize=(8.4, 4.4))
show_mask(axs[0, 0], fimg, mask)
draw_box(axs[0, 0], box[0])
axs[0, 0].set_title("original %d x %d" % (W, H), fontsize=9)
lost = 0
for k, ax in enumerate(axs.ravel()[1:]):
    a_img, a_box, a_mask, keep = G.random_augment(fimg, box, mask, g)
    show_mask(ax, a_img, a_mask)
    for b in a_box:
        draw_box(ax, b)
    lost += int((~keep).sum())
    ax.set_title("augmentation %d%s" % (k + 1, "" if keep.all() else " (box dropped)"), fontsize=9)
for ax in axs.ravel():
    ax.axis("off")
print("\nseven random augmentations of %s at 128 x 128: %d of the 7 boxes were dropped (too little of the pet left)"
      % (name, lost))
print(labplot.save(fig, "lab03_augment"))

# How often does a random crop cut a pet's box below a quarter? Measured on 400 training photographs.
df = cv.pets("train")
df = df[df.pet_parts == 1].sample(400, random_state=3)
g = torch.Generator().manual_seed(4)
kept, frac = 0, []
for r in df.itertuples():
    b = pet_box(r)
    top, left, h, w = G.random_crop_params(int(r.height), int(r.width), g)
    nb = b.clone()
    nb[:, [0, 2]] -= left
    nb[:, [1, 3]] -= top
    cut, keep = G.clip_boxes(nb, w, h, 0.0)
    frac.append(area(cut[0]) / area(nb[0]) if keep.all() else 0.0)
frac = np.array(frac)
print("random crops of 400 training photographs (area 40%%-100%%): the pet's box keeps all of its area in %.0f%% of"
      " them, at least half in %.0f%%, under a quarter (dropped) in %.0f%%"
      % (100 * (frac > 0.999).mean(), 100 * (frac >= 0.5).mean(), 100 * (frac < 0.25).mean()))

# 5. The same flip and crop by torchvision's transforms v2
from torchvision import tv_tensors  # noqa: E402
import torchvision.transforms.v2 as T  # noqa: E402
tb = tv_tensors.BoundingBoxes(box.float(), format="XYXY", canvas_size=(H, W))
tm = tv_tensors.Mask(mask)
f_img, f_box, f_mask = T.RandomHorizontalFlip(p=1.0)(fimg, tb, tm)
o_img, o_box, o_mask = G.hflip(fimg, box, mask)
print("\nflip: torchvision's box %s, yours %s; images equal: %s; masks equal: %s"
      % ([round(v, 1) for v in f_box[0].tolist()], [round(v, 1) for v in o_box[0].tolist()],
         torch.equal(f_img, o_img), torch.equal(f_mask, o_mask)))
crop = (20, 20, 100, 150)
c_img = TF.resized_crop(fimg, *crop, size=[128, 128], antialias=True)
c_box = TF.resized_crop(tb, *crop, size=[128, 128])
c_mask = TF.resized_crop(tm, *crop, size=[128, 128])
o_img, o_box, o_mask, _ = G.resized_crop(fimg, box, mask, crop, (128, 128))
print("resized crop (top 20, left 20, 100 x 150 -> 128 x 128): torchvision's box %s, yours %s; images differ by at "
      "most %.1e; masks agree at %.1f%% of pixels (torchvision resizes masks with 'nearest', which picks the pixel "
      "up and to the left of 'nearest-exact')"
      % ([round(v, 1) for v in c_box[0].tolist()], [round(v, 1) for v in o_box[0].tolist()],
         (c_img - o_img).abs().max(), 100 * (c_mask == o_mask).float().mean()))

# 6. Pet mosaics
val = [Mo.make_mosaic("val", k, seed=1) for k in range(6)]
fig, axs = plt.subplots(2, 6, figsize=(9.6, 3.6))
cmap = plt.get_cmap("tab10")
for k, d in enumerate(val):
    axs[0, k].imshow(d["image"].permute(1, 2, 0).numpy())
    for b, lab in zip(d["boxes"], d["labels"]):
        draw_box(axs[0, k], b, colour="#D55E00" if lab == 0 else "#0072B2", style="-" if lab == 0 else "--", lw=1.4,
                 label=Mo.SPECIES_NAMES[lab])
    inst = d["inst"].numpy().astype(float)
    show = np.ones(inst.shape + (3,))
    for j in range(1, len(d["boxes"]) + 1):
        show[inst == j] = cmap((j - 1) % 10)[:3]
    show[inst == 255] = 0.0
    axs[1, k].imshow(show)
    axs[0, k].set_title("%d pet%s" % (len(d["boxes"]), "" if len(d["boxes"]) == 1 else "s"), fontsize=9)
for ax in axs.ravel():
    ax.axis("off")
print("\n" + labplot.save(fig, "lab03_mosaics"))

with cv.Timer() as t:
    many = [Mo.make_mosaic("val", k, seed=1) for k in range(300)]
n = np.array([len(d["boxes"]) for d in many])
sides = np.concatenate([np.sqrt(((d["boxes"][:, 2] - d["boxes"][:, 0]) * (d["boxes"][:, 3] - d["boxes"][:, 1]))
                                .numpy()) for d in many])
cats = sum(int((d["labels"] == 0).sum()) for d in many)
print("300 validation mosaics (160 x 160) in %.1f s: pets per mosaic 1: %d, 4: %d, 9: %d; %d pets in all, %d cats and "
      "%d dogs; box side (square root of the area) from %.0f to %.0f pixels, median %.0f"
      % (t.seconds, (n == 1).sum(), (n == 4).sum(), (n == 9).sum(), n.sum(), cats, n.sum() - cats, sides.min(),
         sides.max(), np.median(sides)))
grid_of = np.concatenate([np.full(len(d["boxes"]), len(d["boxes"])) for d in many])
fig, ax = plt.subplots(figsize=(5.6, 2.8))
ax.hist([sides[grid_of == g] for g in (9, 4, 1)], bins=np.arange(0, 168, 8), stacked=True, edgecolor="white",
        color=[labplot.PALETTE[k] for k in (0, 1, 2)], label=["9 cells", "4 cells", "1 cell"])
ax.set_xlabel("box side in pixels (square root of the box area)")
ax.set_ylabel("pets")
ax.set_title("Pet sizes in 300 validation mosaics")
ax.legend(fontsize=8)
print(labplot.save(fig, "lab03_sizes"))
