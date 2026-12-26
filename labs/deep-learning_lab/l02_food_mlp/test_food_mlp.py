"""Tests of food_mlp.py (Lab 2). Run: make test (or python3 test_food_mlp.py)."""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import torch  # noqa: E402
from torch import nn  # noqa: E402
from torch.utils.data import DataLoader, Dataset  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import food_mlp as F  # noqa: E402

# 2.1, 2.2 on a small table whose answer is known
toy = pd.DataFrame({n: [0.0, np.e - 1, np.nan, np.e ** 2 - 1] for n in F.NUTRIENTS})
toy["nova_group"] = pd.array([4, 1, 4, 3], dtype="Int8")
mean, sd = F.fit_stats(toy)
check(np.allclose(mean, 1.0) and np.allclose(sd, np.sqrt(2 / 3)), "log(1 + x) of 0, e - 1, e^2 - 1: mean 1, sd sqrt(2/3)")
X, y = F.features(toy, (mean, sd))
check(X.dtype == torch.float32 and X.shape == (4, 14), "14 float32 features per row")
check(torch.allclose(X[0, :7], torch.full((7,), -1 / np.sqrt(2 / 3), dtype=torch.float32)), "standardised")
check(bool((X[2, :7] == 0).all()) and bool((X[2, 7:] == 1).all()) and bool((X[0, 7:] == 0).all()),
      "a gap: filled with 0 and flagged")
check_eq(y.tolist(), [1.0, 0.0, 1.0, 0.0], "y = 1 for NOVA 4")

tr, va = F.tables()
check_eq((len(tr), len(va)), (3425, 1192), "the training and validation products with a NOVA group")
stats = F.fit_stats(tr)
ds = F.FoodTable(tr, stats)
check(isinstance(ds, Dataset) and len(ds) == 3425, "a Dataset of 3,425 rows")
x0, y0 = ds[0]
check(x0.shape == (14,) and y0.shape == (), "ds[0] is one row: 14 features and a label")

# 2.4
m = F.MLP(14, (32, 16))
check(isinstance(m.net, nn.Sequential), "the layers are in self.net")
check_eq(sum(p.numel() for p in m.parameters()), 14 * 32 + 32 + 32 * 16 + 16 + 16 + 1, "the number of parameters")
check(m(torch.zeros(5, 14)).shape == (5,), "one logit per row")
check_eq(sum(p.numel() for p in F.MLP(14, ()).parameters()), 15, "hidden=() is logistic regression")

# 2.5 to 2.7
torch.manual_seed(0)
dev = torch.device("cpu")
tl = DataLoader(ds, batch_size=64, shuffle=True, generator=torch.Generator().manual_seed(0))
vl = DataLoader(F.FoodTable(va, stats), batch_size=256)
lossf = nn.BCEWithLogitsLoss()
m = F.MLP(14, (64, 64))
opt = torch.optim.Adam(m.parameters(), lr=1e-3)
before = F.evaluate(m, vl, lossf, dev)
check(isinstance(before[0], float) and 0 <= before[1] <= 1, "evaluate gives (loss, accuracy)")
check(not m.training, "evaluate leaves the model in evaluation mode")
w0 = m.net[0].weight.detach().clone()
l1 = F.train_epoch(m, tl, opt, lossf, dev)
check(m.training and not torch.equal(w0, m.net[0].weight), "train_epoch trains: the weights change")
check(isinstance(l1, float) and l1 > 0, "train_epoch gives the mean loss")
hist = F.fit(m, tl, vl, opt, lossf, dev, epochs=8)
check_eq(len(hist), 8, "one entry per epoch")
check(set(hist[0]) >= {"epoch", "train_loss", "val_loss", "val_acc"}, "the keys of the history")
best = min(h["val_loss"] for h in hist)
check(abs(F.evaluate(m, vl, lossf, dev)[0] - best) < 1e-6, "the model ends with its best weights")
check(max(h["val_acc"] for h in hist) > 0.75, "above 75% on the validation products (logistic regression: about 72%)")

# 2.8, 2.9
with tempfile.TemporaryDirectory() as d:
    path = os.path.join(d, "m.pt")
    F.save(m, path)
    m2 = F.load(path)
    xb = next(iter(vl))[0]
    check(torch.equal(m.eval()(xb), m2(xb)), "the loaded network gives the same logits")
    check(not m2.training, "load returns the network in evaluation mode")
report("test_food_mlp")
