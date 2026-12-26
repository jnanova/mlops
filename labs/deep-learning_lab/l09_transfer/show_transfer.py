"""show_transfer.py (Lab 9): the four strategies on 10, 20, 50 and 200 labelled images per target class, three
draws of the images each; and what the pretrained body already sees in the target classes before any training."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import torch  # noqa: E402

import dl  # noqa: E402
import images  # noqa: E402
import labplot  # noqa: E402
import train as T  # noqa: E402
import transfer as TL  # noqa: E402

labplot.setup()
dev = dl.device()
print(dl.show_device(dev))
with dl.Timer(dev) as t:
    src = TL.source_network(dev, verbose=True)
print("the source network: %d parameters (%.0f s to load or train)" % (dl.count_params(src), t.seconds))
src_acc = T.evaluate(src, images.loaders(batch=1000, classes=TL.SOURCE)[1], torch.nn.CrossEntropyLoss(), dev)[1]
print("its accuracy on the validation images of the SOURCE classes: %.4f" % src_acc)

STRATS = ["scratch", "probe", "finetune", "finetune, body lr / 10"]
SIZES = [10, 20, 50, 200]
SEEDS = [0, 1, 2]
res = {s: {n: [] for n in SIZES} for s in STRATS}
print("\naccuracy on the %s target validation images (150 steps of 32 images; three draws of the labelled images)"
      % format(len(TL.target_val(dev).dataset), ","))
print("%-24s" % "labels per class" + "".join("%16d" % n for n in SIZES))
with dl.Timer(dev) as t:
    for s in STRATS:
        for n in SIZES:
            for seed in SEEDS:
                res[s][n].append(TL.run(s, n, dev, seed=seed, source=src))
        print("%-24s" % s + "".join("   %.3f +- %.3f" % (torch.tensor(res[s][n]).mean(), torch.tensor(res[s][n]).std())
                                    for n in SIZES))
print("(%d runs in %.0f s)" % (len(STRATS) * len(SIZES) * len(SEEDS), t.seconds))

fig, ax = plt.subplots(figsize=(6.4, 3.9))
for s, mk in zip(STRATS, "osD^"):
    m = [torch.tensor(res[s][n]).mean().item() for n in SIZES]
    lo = [min(res[s][n]) for n in SIZES]
    hi = [max(res[s][n]) for n in SIZES]
    ax.plot(SIZES, m, marker=mk, label=s)
    ax.fill_between(SIZES, lo, hi, alpha=0.15)
ax.set_xscale("log")
ax.set_xticks(SIZES)
ax.set_xticklabels([str(n) for n in SIZES])
ax.set_xlabel("labelled training images per target class (log scale)")
ax.set_ylabel("target validation accuracy")
ax.set_title("Transfer from five Fashion-MNIST classes to the other five")
ax.legend(fontsize=8)
print(labplot.save(fig, "lab09_transfer_curves"))

# what the bodies see: the 64 features before the last layer, for 1,000 target validation images, projected on
# their first two principal components; the pretrained body against a body with random weights
va = TL.target_val(dev)
xv, yv = va.dataset.tensors
x, y = xv[:1000].to(dev), yv[:1000]


@torch.no_grad()
def features(model):
    model.eval()
    return model.head[:-1](model.blocks(model.stem(x))).cpu()


dl.seed(0)
rand = TL.resnet(5).to(dev)
fig, axs = plt.subplots(1, 2, figsize=(9.0, 3.9))
for a, (title, m) in zip(axs, (("a body with random weights", rand), ("the body trained on the SOURCE classes", src))):
    f = features(m)
    f = f - f.mean(0)
    _, _, v = torch.pca_lowrank(f, q=2, center=False)
    z = f @ v
    for c in range(5):
        a.scatter(z[y == c, 0], z[y == c, 1], s=6, alpha=0.6, label=dl.FASHION_CLASSES[TL.TARGET[c]])
    a.set_title(title, fontsize=9)
    a.set_xlabel("principal component 1")
    a.set_ylabel("principal component 2")
axs[1].legend(fontsize=7, markerscale=2)
fig.suptitle("Features of 1,000 TARGET images before any training on them", fontsize=10)
print(labplot.save(fig, "lab09_features"))
