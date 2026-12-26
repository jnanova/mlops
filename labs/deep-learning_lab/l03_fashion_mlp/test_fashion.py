"""Tests of fashion.py (Lab 3). Run: make test (or python3 test_fashion.py)."""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
from torch import nn  # noqa: E402

import dl  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import fashion as F  # noqa: E402

torch.manual_seed(0)
# 3.1, 3.2
x = torch.tensor([[[0, 255], [255, 0]]], dtype=torch.uint8)
m, s = F.pixel_stats(x)
check(abs(m - 0.5) < 1e-7 and abs(s - torch.tensor([0.0, 1, 1, 0]).std().item()) < 1e-7, "the stats of a tiny image")
z = F.normalise(x, 0.5, 0.5)
check(z.dtype == torch.float32 and z.shape == (1, 1, 2, 2), "N x 1 x H x W, float32")
check(torch.equal(z.flatten(), torch.tensor([-1.0, 1, 1, -1])), "(x / 255 - mean) / sd")

# 3.3
tr, va = F.make_loaders(batch=100, seed=0)
check_eq((len(tr.dataset), len(va.dataset)), (50000, 10000), "50,000 for training, 10,000 for validation")
xb, yb = next(iter(tr))
check(xb.shape == (100, 1, 28, 28) and yb.shape == (100,), "a batch of 100 images and labels")
allx = tr.dataset.tensors[0]
check(abs(allx.mean().item()) < 1e-3 and abs(allx.std().item() - 1) < 1e-3, "training pixels: mean 0, sd 1")
xb2, _ = next(iter(F.make_loaders(batch=100, seed=0)[0]))
check(torch.equal(xb, xb2), "the same seed gives the same order")

# 3.4
check_eq(sum(p.numel() for p in F.mlp(2, 100).parameters()), 784 * 100 + 100 + 100 * 100 + 100 + 1010,
         "parameters of mlp(2, 100)")
check_eq(sum(p.numel() for p in F.mlp(0, 7).parameters()), 7850, "mlp(0, w) is softmax regression")
check(F.mlp(3, 64)(xb).shape == (100, 10), "ten logits per image")

# 3.5
dl.seed(0)
losses = F.overfit_one_batch(F.mlp(2, 256), xb[:64], yb[:64], steps=150, lr=1e-3)
check(len(losses) == 150 and losses[-1] < 0.01 < losses[0], "one batch is learnt by heart")

# 3.6: the five timed steps (500 images) take less time than the whole call, so the images per second are at least
# 500 over the seconds of the call, on any computer and however busy it is (seconds, or batches per second, are less)
t = time.perf_counter()
ips = F.images_per_second(F.mlp(2, 256), tr, torch.device("cpu"), batches=5)
t = time.perf_counter() - t
check(isinstance(ips, float) and ips >= 500 / t, "images per second: the 500 images over the seconds they took")

# 3.7, 3.8
mdl = F.mlp(1, 32)
p = F.predict(mdl, xb, torch.device("cpu"), batch=30)
check(p.shape == (100,) and p.dtype == torch.long and torch.equal(p, mdl(xb).argmax(1)), "predict in slices")
check(not mdl.training, "predict sets evaluation mode")
C = F.confusion(torch.tensor([0, 0, 1, 2, 2, 2]), torch.tensor([0, 1, 1, 2, 0, 2]), k=3)
check(torch.equal(C, torch.tensor([[1, 1, 0], [0, 1, 0], [1, 0, 2]])), "the confusion matrix of six answers")
report("test_fashion")
