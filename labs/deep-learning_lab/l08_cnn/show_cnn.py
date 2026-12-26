"""show_cnn.py (Lab 8): LeNet and a small ResNet trained on Fashion-MNIST; the first-layer filters; saliency maps
and Grad-CAM; and the final network on the test set, once."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import torch  # noqa: E402
from torch import nn  # noqa: E402

import cnn as C  # noqa: E402
import dl  # noqa: E402
import images  # noqa: E402
import labplot  # noqa: E402
import optimsched  # noqa: E402
import train as T  # noqa: E402

labplot.setup()
dev = dl.device()
print(dl.show_device(dev))
tr, va = images.loaders(batch=128, seed=0)
EPOCHS = 8
lossf = nn.CrossEntropyLoss()
models = {}
for name, make, aug in (("LeNet", C.LeNet, False), ("SmallResNet", C.SmallResNet, False),
                        ("SmallResNet + augmentation", C.SmallResNet, True)):
    dl.seed(0)
    m = make().to(dev)
    loader = images.Augmented(tr, torch.Generator().manual_seed(1)) if aug else tr
    opt = torch.optim.AdamW(m.parameters(), lr=2e-3, weight_decay=0.05)
    sch = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: optimsched.warmup_cosine(s, len(tr) // 2, EPOCHS * len(tr)))
    print("\n%s: %d parameters; AdamW lr 2e-3, warm-up and cosine, %d epochs" % (name, dl.count_params(m), EPOCHS))
    hist = T.fit(m, loader, va, opt, lossf, dev, epochs=EPOCHS, sched=sch, keep_best=False)
    models[name] = (m, hist)

fig, ax = plt.subplots(figsize=(6.4, 3.8))
for name, (m, hist) in models.items():
    ax.plot([h["epoch"] for h in hist], [h["val_acc"] for h in hist], marker="o", label=name)
ax.axhline(0.8869, color="grey", ls="--", lw=1)
ax.text(1, 0.889, "best perceptron of Lab 3", fontsize=8, color="grey")
ax.set_xlabel("epoch")
ax.set_ylabel("validation accuracy")
ax.set_title("Convolutional networks on Fashion-MNIST")
ax.legend()
print(labplot.save(fig, "lab08_curves"))

# the network for the rest of the lab, and for the test set: the one with the best validation accuracy, chosen
# before the test set is opened
final_name = max(models, key=lambda n: max(h["val_acc"] for h in models[n][1]))
final, _ = models[final_name]
print("chosen on validation: %s" % final_name)
w = final.stem[0].weight.detach().cpu()[:, 0]
fig, axs = plt.subplots(2, 8, figsize=(9.0, 2.6))
for i, a in enumerate(axs.flat):
    a.imshow(w[i], cmap="RdBu_r", vmin=-w.abs().max(), vmax=w.abs().max())
    a.set_xticks([])
    a.set_yticks([])
    a.grid(False)
fig.suptitle("The 16 learnt 3 x 3 kernels of the first layer (red positive, blue negative)", fontsize=10)
print(labplot.save(fig, "lab08_filters"))

xv, yv = va.dataset.tensors
idx = torch.tensor([int(torch.nonzero(yv == c)[0]) for c in (0, 1, 2, 5, 7, 8, 9, 6)])
x, y = xv[idx].to(dev), yv[idx].to(dev)
sal = C.saliency(final, x, y).cpu()
cam = C.grad_cam(final, final.blocks[-1], x, y).cpu()
with torch.no_grad():
    pred = final(x).argmax(1).cpu()
fig, axs = plt.subplots(3, 8, figsize=(11.0, 4.6))
for j in range(8):
    axs[0, j].imshow(x[j, 0].cpu(), cmap="gray_r")
    axs[0, j].set_title("%s\n(said: %s)" % (dl.FASHION_CLASSES[y[j]], dl.FASHION_CLASSES[pred[j]]), fontsize=7)
    axs[1, j].imshow(sal[j], cmap="hot")
    axs[2, j].imshow(x[j, 0].cpu(), cmap="gray_r")
    axs[2, j].imshow(cam[j], cmap="jet", alpha=0.45)
for a in axs.flat:
    a.set_xticks([])
    a.set_yticks([])
    a.grid(False)
axs[1, 0].set_ylabel("saliency", fontsize=8)
axs[2, 0].set_ylabel("Grad-CAM", fontsize=8)
print(labplot.save(fig, "lab08_saliency_gradcam"))

for name, (m, hist) in models.items():
    print("%-28s best val acc %.4f (epoch %d); last %.4f" % (name, max(h["val_acc"] for h in hist),
                                                              max(hist, key=lambda h: h["val_acc"])["epoch"],
                                                              hist[-1]["val_acc"]))
acc, Cm = C.test_once(final, dev)
print("\nTHE TEST SET, ONCE: %s, %d test images: accuracy %.4f" % (final_name, int(Cm.sum()), acc))
print("accuracy by class: " + ", ".join("%s %.2f" % (n, Cm[i, i].item() / Cm[i].sum().item())
                                        for i, n in enumerate(dl.FASHION_CLASSES)))
off = Cm.clone()
off.fill_diagonal_(0)
top = off.flatten().topk(3)
pairs = ["%s predicted as %s %d" % (dl.FASHION_CLASSES[k // 10], dl.FASHION_CLASSES[k % 10], v)
         for v, k in zip(top.values.tolist(), top.indices.tolist())]
print("commonest confusions: " + ", ".join(pairs))
os.makedirs("out", exist_ok=True)
torch.save(final.state_dict(), "out/resnet_fashion.pt")
