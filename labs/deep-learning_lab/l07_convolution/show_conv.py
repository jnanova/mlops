"""show_conv.py (Lab 7): four filters chosen by hand on a Fashion-MNIST image; the three convolutions timed; the
memory that im2col costs; and the receptive field and the cost of the layers of two networks."""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402

import conv as C  # noqa: E402
import dl  # noqa: E402
import images  # noqa: E402
import labplot  # noqa: E402

labplot.setup()
print(dl.show_device())
xt, yt = dl.fashion("train")
pick = [0, 3]                                        # training images 0 and 3: an ankle boot and a dress
img = images.normalise(xt[pick])
print("training images %d and %d: %s and %s" % (pick[0], pick[1], dl.FASHION_CLASSES[yt[pick[0]]], dl.FASHION_CLASSES[yt[pick[1]]]))
k = torch.tensor([[[-1.0, 0, 1], [-2, 0, 2], [-1, 0, 1]],          # vertical edges (Sobel)
                  [[-1.0, -2, -1], [0, 0, 0], [1, 2, 1]],          # horizontal edges (Sobel)
                  [[1.0, 1, 1], [1, 1, 1], [1, 1, 1]],             # blur (the mean of 3 x 3)
                  [[0.0, -1, 0], [-1, 5, -1], [0, -1, 0]]])        # sharpen
k[2] /= 9
names = ["vertical edges", "horizontal edges", "blur", "sharpen"]
y = C.conv2d_im2col(img, k.unsqueeze(1), padding=1)
print("4 hand-made 3 x 3 kernels on 2 images: output %s; the same as F.conv2d: %s" % (
    tuple(y.shape), torch.allclose(y, F.conv2d(img, k.unsqueeze(1), padding=1), atol=1e-5)))
fig, axs = plt.subplots(2, 5, figsize=(11.0, 4.6))
for r in range(2):
    axs[r, 0].imshow(img[r, 0], cmap="gray_r")
    axs[r, 0].set_title("input: %s" % dl.FASHION_CLASSES[yt[pick[r]]], fontsize=9)
    for c in range(4):
        axs[r, c + 1].imshow(y[r, c], cmap="RdBu_r" if c < 2 else "gray_r")
        axs[r, c + 1].set_title(names[c], fontsize=9)
for a in axs.flat:
    a.set_xticks([])
    a.set_yticks([])
    a.grid(False)
print(labplot.save(fig, "lab07_filters"))

# the three ways, timed (best of 3)
x = images.normalise(xt[:16])
w = torch.randn(8, 1, 5, 5)
b = torch.randn(8)


def best(f, reps=3):
    t = []
    for _ in range(reps):
        t0 = time.perf_counter()
        f()
        t.append(time.perf_counter() - t0)
    return min(t)


tl = best(lambda: C.conv2d_loops(x, w, b, 1, 2), 1)
ti = best(lambda: C.conv2d_im2col(x, w, b, 1, 2))
tf = best(lambda: F.conv2d(x, w, b, padding=2))
print("\n16 images 28 x 28, 8 kernels 5 x 5, padding 2:")
print("  loops      %9.1f ms" % (1000 * tl))
print("  im2col     %9.3f ms  (%.0f times faster than the loops)" % (1000 * ti, tl / ti))
print("  F.conv2d   %9.3f ms" % (1000 * tf))
cols = C.im2col(x, 5, 1, 2)
print("im2col turns %d input numbers into a matrix of %s = %d numbers: each pixel copied up to %d times" % (
    x.numel(), tuple(cols.shape), cols.numel(), 25))

print("\nthe receptive field (pixels of the input that one unit sees) and the jump, layer by layer")
for name, layers in (("LeNet-style: conv 5, pool 2, conv 5, pool 2", [(5, 1), (2, 2), (5, 1), (2, 2)]),
                     ("three 3 x 3 convolutions", [(3, 1)] * 3),
                     ("ResNet stem: conv 7/2, pool 3/2, then four 3 x 3", [(7, 2), (3, 2)] + [(3, 1)] * 4)):
    acc = []
    for i in range(1, len(layers) + 1):
        acc.append("%d/%d" % C.receptive_field(layers[:i]))
    print("  %-48s %s" % (name, "  ".join(acc)))

print("\nthe layers of a LeNet-style network on 28 x 28 images: parameters and multiply-adds per image")
rows, tot_p, tot_m = [("conv 1 -> 6, 5 x 5, padding 2", (1, 6, 5, 28, 28)),
                      ("conv 6 -> 16, 5 x 5", (6, 16, 5, 10, 10))], 0, 0
for name, a in rows:
    p, mm = C.conv_cost(*a)
    tot_p, tot_m = tot_p + p, tot_m + mm
    print("  %-34s %8d %12d" % (name, p, mm))
for name, (i, o) in (("linear 400 -> 120", (400, 120)), ("linear 120 -> 84", (120, 84)), ("linear 84 -> 10", (84, 10))):
    p, mm = i * o + o, i * o
    tot_p, tot_m = tot_p + p, tot_m + mm
    print("  %-34s %8d %12d" % (name, p, mm))
print("  %-34s %8d %12d" % ("total", tot_p, tot_m))
print("the same first layer as a fully connected one, 784 -> 6 x 28 x 28: %d parameters" % (784 * 4704 + 4704))
