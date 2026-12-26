"""Tests of transfer.py (Lab 9). Run: make test (or python3 test_transfer.py). The tests use an untrained network,
so they do not need make pretrain."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
from torch import nn  # noqa: E402

import dl  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import transfer as TL  # noqa: E402

torch.manual_seed(0)
# 9.1
x, y = TL.few_shot(10, seed=0)
check(x.shape == (50, 1, 28, 28) and x.dtype == torch.float32, "10 images of each of 5 classes, normalised")
check_eq(torch.bincount(y).tolist(), [10] * 5, "labels 0 to 4, ten each")
x2, y2 = TL.few_shot(10, seed=0)
check(torch.equal(x, x2) and not torch.equal(x, TL.few_shot(10, seed=1)[0]), "the seed decides the images")
xt, yt = dl.fashion("train")
sandals = (xt[yt == 5].float() / 255 - 0.2855) / 0.3528
check(all(float((sandals - x[i, 0]).abs().amax(dim=(1, 2)).min()) < 1e-5 for i in range(50) if y[i] == 0),
      "label 0 is the Sandal class (label 5 of Fashion-MNIST)")

# 9.2
src = TL.resnet(5)
m = TL.new_head(src, 3)
check_eq(m.head[-1].out_features, 3, "a head of 3 outputs")
check(torch.equal(m.stem[0].weight, src.stem[0].weight) and m.stem[0].weight is not src.stem[0].weight,
      "a copy: the same body weights, not the same tensors")
check(src.head[-1].out_features == 5, "the source network is unchanged")

# 9.3, 9.4
n = TL.freeze_body(m)
check_eq(n, 64 * 3 + 3, "only the head learns: 195 numbers")
check(not m.stem[0].weight.requires_grad and m.head[-1].weight.requires_grad, "the body frozen, the head not")
m.train()
check_eq(TL.set_bn_eval(m), 9, "nine batch-norm layers")
check(all(not b.training for b in m.modules() if isinstance(b, nn.BatchNorm2d)) and m.head.training,
      "batch norm in evaluation mode, the rest still training")

# 9.5
gr = TL.two_rates(TL.new_head(src, 5), 1e-4, 1e-2)
check_eq([g["lr"] for g in gr], [1e-4, 1e-2], "two rates")
check_eq([sum(p.numel() for p in g["params"]) for g in gr], [dl.count_params(src) - 325, 325],
         "the body, then the head (64 x 5 + 5)")

# 9.6
m = TL.new_head(src, 5)
TL.freeze_body(m)
before = {k: v.clone() for k, v in m.state_dict().items()}
opt = torch.optim.AdamW([p for p in m.parameters() if p.requires_grad], lr=1e-2)
losses = TL.train_steps(m, x, y, opt, steps=30, batch=16, seed=0, frozen=True)
after = m.state_dict()
check(len(losses) == 30 and sum(losses[-5:]) < sum(losses[:5]), "30 steps; the loss falls")
check(all(torch.equal(before[k], after[k]) for k in before if not k.startswith("head.")),
      "frozen: no weight and no running statistic of the body changed")
check(not torch.equal(before["head.2.weight"], after["head.2.weight"]), "the head learnt")
report("test_transfer")
