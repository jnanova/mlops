"""train_vit.py (Lab 13): on the 37 breeds at 64 x 64, all from random numbers and for the same number of epochs:
ResNetS; the ViT of this lab; the same ViT taught by a teacher (the course's ResNetS fine-tuned on the breeds,
models/resnet_s_pets37.pt, which sees the same crops at 112 x 112). Then the distilled ViT's attention."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import math  # noqa: E402

import matplotlib.pyplot as plt  # noqa: E402
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402

import cv  # noqa: E402
import labplot  # noqa: E402
import pets_given as P  # noqa: E402
import vit as V  # noqa: E402

labplot.setup()
torch.set_num_threads(min(4, torch.get_num_threads()))
EPOCHS = int(os.environ.get("EPOCHS", 10))
dev = cv.device()
print(cv.show_device(dev))
teacher = cv.load_model("resnet_s_pets37").to(dev).eval()


def small(x):
    return F.interpolate(x, size=(64, 64), mode="bilinear", align_corners=False, antialias=True)


def train(net, distil):
    cv.seed(13)
    net.to(dev)
    train = P.loader("train", 112, True, 64, 2)
    val = P.loader("val", 112, False, 128, 2)
    decay = [p for p in net.parameters() if p.ndim > 1]
    rest = [p for p in net.parameters() if p.ndim <= 1]
    opt = torch.optim.AdamW([dict(params=decay, weight_decay=0.05), dict(params=rest, weight_decay=0.0)], lr=1e-3)
    total, warm, step = EPOCHS * len(train), len(train), 0
    for ep in range(1, EPOCHS + 1):
        net.train()
        with cv.Timer() as t:
            for x, y in train:
                f = step / warm if step < warm else 0.5 * (1 + math.cos(math.pi * (step - warm) / (total - warm)))
                for g in opt.param_groups:
                    g["lr"] = 1e-3 * f
                x, y = x.to(dev), y.to(dev)
                out = net(small(x))
                if distil:
                    with torch.no_grad():
                        tl = teacher(x)
                    loss = V.distill_loss(out, tl, y, 4.0, 0.5)
                else:
                    loss = F.cross_entropy(out, y, label_smoothing=0.1)
                opt.zero_grad(set_to_none=True)
                loss.backward()
                opt.step()
                step += 1
        net.eval()
        right = n = 0
        with torch.no_grad():
            for x, y in val:
                right += int((net(small(x.to(dev))).argmax(1).cpu() == y).sum())
                n += len(y)
        print("  epoch %2d  validation accuracy %.3f  %.0f s" % (ep, right / n, t.seconds), flush=True)
    return right / n


with torch.no_grad():
    right = n = 0
    for x, y in P.loader("val", 112, False, 128, 2):
        right += int((teacher(x.to(dev)).argmax(1).cpu() == y).sum())
        n += len(y)
print("the teacher (ResNetS fine-tuned from Nette-20, 112 x 112): validation accuracy %.3f" % (right / n))
results = {}
for name, make, distil in (("ResNetS from scratch", lambda: cv.ResNetS(37), False),
                           ("ViT from scratch", lambda: V.ViT(37), False),
                           ("ViT distilled from the teacher", lambda: V.ViT(37), True)):
    cv.seed(13)          # before the network is made: its first weights are random numbers too
    net = make()
    print("\n%s: %d parameters, %d epochs at 64 x 64" % (name, cv.count_params(net), EPOCHS))
    results[name] = train(net, distil)
print("\nvalidation accuracy after %d epochs: " % EPOCHS + "; ".join("%s %.3f" % kv for kv in results.items()))
torch.save(net.cpu().state_dict(), "vit_distilled.pt")

# Attention of the distilled ViT
net = net.to(dev).eval()
names = cv.pets("val").name.tolist()[::150][:4]
fig, axs = plt.subplots(3, 4, figsize=(7.2, 5.6))
for j, nm in enumerate(names):
    x = cv.normalise(P.eval_crop(cv.read_image(nm), 64))[None].to(dev)
    with torch.no_grad():
        net(x)
    attns = [b.attn.last.cpu() for b in net.blocks]
    r = V.rollout(attns)[0].view(8, 8)
    last = attns[-1][0, :, 0, 1:].mean(0).view(8, 8)
    img = P.eval_crop(cv.read_image(nm), 64).permute(1, 2, 0).numpy()
    axs[0, j].imshow(img)
    axs[0, j].set_title(nm.rsplit("_", 1)[0].replace("_", " "), fontsize=8)
    for row, m, t in ((1, last, "last layer, [CLS] row"), (2, r, "rollout")):
        axs[row, j].imshow(img)
        axs[row, j].imshow(F.interpolate(m[None, None], size=(64, 64), mode="nearest")[0, 0].numpy(), cmap="gray_r",
                           alpha=0.7)
        axs[row, j].set_title(t, fontsize=8)
for ax in axs.ravel():
    ax.axis("off")
print(labplot.save(fig, "lab13_attention"))
