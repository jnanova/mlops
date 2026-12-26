"""Tests of regularise.py (Lab 5). Run: make test (or python3 test_regularise.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
from torch import nn  # noqa: E402

import images  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import regularise as R  # noqa: E402

torch.manual_seed(0)
# 5.1
d = R.Dropout(0.3)
x = torch.ones(200, 500)
y = d(x)
zeros = (y == 0).float().mean().item()
check(abs(zeros - 0.3) < 0.01, "about 30% of the units are zero in training")
check(torch.allclose(y[y != 0], torch.full_like(y[y != 0], 1 / 0.7)), "the others are scaled by 1 / (1 - p)")
check(abs(y.mean().item() - 1) < 0.01, "the mean is kept")
d.eval()
check(torch.equal(d(x), x), "evaluation mode: nothing changes")
check(torch.equal(R.Dropout(0.0)(x), x), "p = 0: nothing changes")

# 5.2, 5.3
img = torch.full((3, 1, 28, 28), -1.0)
img[:, :, 10:18, 3:9] = 2.0                                   # a block on the left
g = torch.Generator().manual_seed(0)
out = R.shift_flip(img, 2, g)
check(out.shape == img.shape and not torch.equal(out, img), "same shape, changed")
check(abs(out.sum().item() - img.sum().item()) < 1e-4, "a shift of 2 keeps the whole block inside the frame")
check(float(out.min()) == -1.0, "the border is filled with the background")
outs = [R.shift_flip(img[:1], 2, g) for _ in range(40)]
right = sum(float(o[0, 0, :, 14:].sum() > o[0, 0, :, :14].sum()) for o in outs)
check(8 < right < 32, "about half of the images are mirrored")
check(torch.equal(R.shift_flip(img, 0, torch.Generator().manual_seed(5)),
                  R.shift_flip(img, 0, torch.Generator().manual_seed(5))), "the same generator, the same result")
tr, _ = images.loaders(batch=50, n_train=200)
aug = R.AugmentedLoader(tr, torch.Generator().manual_seed(0))
check_eq(len(aug), 4, "the length of the loader")
xb, yb = next(iter(aug))
check(xb.shape == (50, 1, 28, 28) and yb.shape == (50,), "batches of (x, y)")

# 5.4
m = nn.Sequential(nn.Linear(4, 3), nn.LayerNorm(3), nn.Linear(3, 2))
gr = R.decay_groups(m, 0.05)
check_eq([len(g["params"]) for g in gr], [2, 4], "2 weight matrices; 2 biases and 2 layer-norm parameters")
check_eq([g["weight_decay"] for g in gr], [0.05, 0.0], "decay on the first group only")

# 5.5
m = nn.Linear(2, 1)
es = R.EarlyStopping(patience=2)
results = []
for v in (1.0, 0.8, 0.9, 0.7, 0.75, 0.71):
    with torch.no_grad():
        m.bias.fill_(v)
    results.append(es.step(v, m))
check_eq(results, [False, False, False, False, False, True], "stops after two epochs without improvement")
es.restore(m)
check(abs(m.bias.item() - 0.7) < 1e-7 and es.best == 0.7, "and gives back the best weights")
report("test_regularise")
