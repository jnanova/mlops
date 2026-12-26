"""show_optim.py (Lab 6): four ways to train the same perceptron on Fashion-MNIST with your optimisers; the
learning-rate range test; warm-up and cosine; the size of the gradients; bfloat16 against float32; and a large
batch made of small ones."""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import torch  # noqa: E402
from torch import nn  # noqa: E402

import dl  # noqa: E402
import images  # noqa: E402
import labplot  # noqa: E402
import optim as O  # noqa: E402
import train as T  # noqa: E402

labplot.setup()
dev = dl.device()
print(dl.show_device(dev))
tr, va = images.loaders(batch=128, seed=0)
EPOCHS = 5
steps_total = EPOCHS * len(tr)


def net():
    dl.seed(0)
    return nn.Sequential(nn.Flatten(), nn.Linear(784, 256), nn.ReLU(), nn.Linear(256, 256), nn.ReLU(),
                         nn.Linear(256, 10)).to(dev)


# 1. the learning-rate range test for SGD with momentum
lrs, losses = O.lr_range_test(net(), tr, 1e-5, 10.0, steps=200)
low = min(range(len(losses)), key=lambda i: losses[i])
print("\nrange test (SGD, momentum 0.9): %d steps; lowest smoothed loss %.3f at lr %.3g; stopped at lr %.3g" % (
    len(lrs), losses[low], lrs[low], lrs[-1]))
fig, ax = plt.subplots(figsize=(6.0, 3.6))
ax.plot(lrs, losses)
ax.axvline(lrs[low] / 10, ls="--", color="grey")
ax.text(lrs[low] / 10, max(losses) * 0.95, " a tenth of the lowest point", fontsize=8)
ax.set_xscale("log")
ax.set_xlabel("learning rate (grows each step)")
ax.set_ylabel("smoothed training loss")
ax.set_title("The learning-rate range test")
print(labplot.save(fig, "lab06_range_test"))
lr_sgd = round(lrs[low] / 10, 3)

# 2. four optimisers
runs = {}
setups = [("SGD, lr %g" % lr_sgd, lambda p: O.SGDMomentum(p, lr=lr_sgd, momentum=0.0), False),
          ("SGD + momentum 0.9, lr %g" % lr_sgd, lambda p: O.SGDMomentum(p, lr=lr_sgd, momentum=0.9), False),
          ("AdamW, lr 1e-3", lambda p: O.AdamW(p, lr=1e-3, weight_decay=0.01), False),
          ("AdamW, lr 3e-3, warm-up + cosine", lambda p: O.AdamW(p, lr=3e-3, weight_decay=0.01), True)]
print("\n%d epochs of %d steps each" % (EPOCHS, len(tr)))
for name, make, sched in setups:
    m = net()
    opt = make(m.parameters())
    sch = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: O.warmup_cosine(s, len(tr) // 2, steps_total)) if sched else None
    hist = T.fit(m, tr, va, opt, nn.CrossEntropyLoss(), dev, epochs=EPOCHS, sched=sch, log=None, keep_best=False)
    runs[name] = hist
    print("%-34s train loss %s | val acc %s" % (name, " ".join("%.3f" % h["train_loss"] for h in hist),
                                                 " ".join("%.3f" % h["val_acc"] for h in hist)))
fig, ax = plt.subplots(figsize=(6.4, 3.8))
for name, hist in runs.items():
    ax.plot([h["epoch"] for h in hist], [h["train_loss"] for h in hist], marker="o", label=name)
ax.set_yscale("log")
ax.set_xlabel("epoch")
ax.set_ylabel("training loss")
ax.set_title("The same network, four optimisers")
ax.legend(fontsize=8)
print(labplot.save(fig, "lab06_optimisers"))

fig, ax = plt.subplots(figsize=(6.0, 3.0))
ax.plot([3e-3 * O.warmup_cosine(s, len(tr) // 2, steps_total) for s in range(steps_total)])
ax.set_xlabel("step")
ax.set_ylabel("learning rate")
ax.set_title("Warm-up for half an epoch, then a cosine to zero")
print(labplot.save(fig, "lab06_schedule"))

# 3. the size of the gradients in one epoch, and clipping
m = net()
opt = O.AdamW(m.parameters(), lr=1e-3)
norms = []
for x, y in tr:
    x, y = x.to(dev), y.to(dev)
    loss = nn.functional.cross_entropy(m(x), y)
    opt.zero_grad()
    loss.backward()
    norms.append(O.clip_by_norm(list(m.parameters()), 1e9))      # measure only: nothing is clipped
    opt.step()
qs = torch.tensor(norms).quantile(torch.tensor([0.5, 0.9, 0.99])).tolist()
print("\nglobal gradient norm over the first epoch: median %.2f, 90%% %.2f, 99%% %.2f, largest %.2f; with "
      "max_norm 1.0, %d of %d steps would be clipped" % (*qs, max(norms), sum(n > 1.0 for n in norms), len(norms)))

# 4. bfloat16 against float32 (on a CPU, bfloat16 is often slower: the speed-up needs tensor cores)
for name, fn in (("float32", T.train_epoch), ("bfloat16 autocast", None)):
    m = net()
    opt = torch.optim.AdamW(m.parameters(), lr=1e-3)
    t0 = time.perf_counter()
    for _ in range(2):
        if fn:
            fn(m, tr, opt, nn.CrossEntropyLoss(), dev)
        else:
            O.train_epoch_bf16(m, tr, opt, dev)
    dl.sync(dev)
    secs = time.perf_counter() - t0
    vl, vacc = T.evaluate(m, va, nn.CrossEntropyLoss(), dev)
    print("%-18s 2 epochs in %5.1f s; val acc %.4f" % (name, secs, vacc))

# 5. one batch of 1,024 as 8 micro-batches of 128
x = torch.cat([b[0] for b, _ in zip(tr, range(8))]).to(dev)
y = torch.cat([b[1] for b, _ in zip(tr, range(8))]).to(dev)
m = net()
g8 = O.accumulated_grads(m, x, y, 8)
m.zero_grad()
nn.functional.cross_entropy(m(x), y).backward()
diff = max(float((a - p.grad).abs().max()) for a, p in zip(g8, m.parameters()))
print("\na batch of %d as 8 micro-batches: largest difference from the whole batch's gradient %.1e" % (len(y), diff))
