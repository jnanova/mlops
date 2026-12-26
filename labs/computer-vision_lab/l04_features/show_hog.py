"""show_hog.py (Lab 4): what HOG sees; a classical baseline (HOG and logistic regression) for the species and the
breeds; what the training and the test pipeline do to one photograph; how fast a DataLoader delivers images."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import torch  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.preprocessing import StandardScaler  # noqa: E402

import cv  # noqa: E402
import hog as Hg  # noqa: E402
import labplot  # noqa: E402
import petsdata as P  # noqa: E402

labplot.setup()
torch.set_num_threads(min(4, torch.get_num_threads()))

# 1. What HOG sees
name = "samoyed_102"
img = Hg.square_grey(name, 96)
mag, ori = Hg.gradients(img)
h = Hg.cell_histograms(mag, ori, 8, 9)
vec = Hg.hog_features(img)
print("%s as a 96 x 96 grey square: %d x %d cells of 8 x 8 pixels, %d x %d blocks of 2 x 2 cells, "
      "HOG vector of %d numbers (%d blocks x 36)" % (name, h.shape[0], h.shape[1], h.shape[0] - 1, h.shape[1] - 1,
                                                      len(vec), len(vec) // 36))
fig, axs = plt.subplots(1, 3, figsize=(8.4, 2.9))
axs[0].imshow(img.numpy(), cmap="gray", vmin=0, vmax=1)
axs[0].set_title("grey, 96 x 96", fontsize=9)
axs[1].imshow(mag.numpy(), cmap="gray_r")
axs[1].set_title("gradient length", fontsize=9)
axs[2].set_facecolor("white")
top = h.max().item()
for r in range(h.shape[0]):
    for c in range(h.shape[1]):
        for k in range(9):
            a = np.deg2rad(k * 20 + 10 + 90)           # draw each bin ALONG the edge: across its gradient
            ln = 3.8 * h[r, c, k].item() / top
            cx, cy = 8 * c + 4, 8 * r + 4
            axs[2].plot([cx - ln * np.cos(a), cx + ln * np.cos(a)], [cy + ln * np.sin(a), cy - ln * np.sin(a)],
                        color="black", lw=1.2, alpha=min(1.0, 0.25 + h[r, c, k].item() / top))
axs[2].set_xlim(0, 96)
axs[2].set_ylim(96, 0)
axs[2].set_aspect("equal")
axs[2].set_title("cell histograms, drawn along the edges", fontsize=9)
for ax in axs:
    ax.set_xticks([])
    ax.set_yticks([])
axs[2].grid(False)
print(labplot.save(fig, "lab04_hog"))

# 2. The classical baseline
tr, va = cv.pets("train"), cv.pets("val")
with cv.Timer() as t:
    Xtr = Hg.hog_split(tr.name.tolist(), 96).numpy()
    Xva = Hg.hog_split(va.name.tolist(), 96).numpy()
print("\nHOG vectors of %d training and %d validation images in %.0f s" % (len(Xtr), len(Xva), t.seconds))
sc = StandardScaler().fit(Xtr)                     # the mean and spread of the TRAINING images only
A, B = sc.transform(Xtr), sc.transform(Xva)
ytr, yva = tr.breed_id.values, va.breed_id.values
dog = (cv.breeds().species == "dog").values
print("guessing the commonest answer: species %.3f (dogs are %.0f%% of the validation images); breeds %.3f"
      % (max(dog[yva].mean(), 1 - dog[yva].mean()), 100 * dog[yva].mean(), np.bincount(yva).max() / len(yva)))
print("logistic regression on the HOG vectors, accuracy on the validation images (C: the inverse strength of the "
      "L2 penalty, chosen on validation):")
print("     C    species   breeds   (species from the breed guessed)")
best = {}
for C in (1e-4, 3e-4, 1e-3, 3e-3):
    sp = LogisticRegression(C=C, max_iter=3000).fit(A, dog[ytr]).predict(B)
    br = LogisticRegression(C=C, max_iter=3000).fit(A, ytr).predict(B)
    print("  %6.4f    %.3f    %.3f    %.3f" % (C, (sp == dog[yva]).mean(), (br == yva).mean(),
                                               (dog[br] == dog[yva]).mean()))
    best["species"] = max(best.get("species", 0), (sp == dog[yva]).mean())
    best["breeds"] = max(best.get("breeds", 0), (br == yva).mean())
print("best on validation: species %.3f, breeds %.3f" % (best["species"], best["breeds"]))

# 3. The two pipelines on one photograph
raw = cv.read_image(name)
cv.seed(4)
fig, axs = plt.subplots(2, 5, figsize=(8.4, 3.6))
axs[0, 0].imshow(raw.permute(1, 2, 0).numpy())
axs[0, 0].set_title("file, %d x %d" % (raw.shape[2], raw.shape[1]), fontsize=8)
axs[1, 0].imshow(P.eval_crop(raw, 96).permute(1, 2, 0).clamp(0, 1).numpy())
axs[1, 0].set_title("test: centre square", fontsize=8)
for k, ax in enumerate(list(axs[0, 1:]) + list(axs[1, 1:])):
    ax.imshow(P.train_crop(raw, 96).permute(1, 2, 0).clamp(0, 1).numpy())   # resizing can overshoot 1 a little
    ax.set_title("training crop %d" % (k + 1), fontsize=8)
for ax in axs.ravel():
    ax.axis("off")
print("\n" + labplot.save(fig, "lab04_crops"))

# 4. How fast is the pipeline?
print("\nimages a second delivered by a DataLoader (training crops at 96 x 96, batches of 64), and the time to the "
      "first batch:")
for workers in (0, 2, 4):
    cv.seed(4)
    ips, first = P.throughput(P.loader("train", 96, True, 64, workers), 20)
    print("  %d worker processes: %5.0f images a second; first batch after %.2f s" % (workers, ips, first))
