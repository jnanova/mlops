"""show_transfer.py (Lab 6): the fine-tuned network of train_transfer.py measured: calibration and temperature
scaling, common corruptions, occlusion maps, and, once, the locked test set of the breeds."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402

import cv  # noqa: E402
import labplot  # noqa: E402
import pets_given as P  # noqa: E402
import transfer as T  # noqa: E402

labplot.setup()
torch.set_num_threads(min(4, torch.get_num_threads()))
SIZE = 112
dev = cv.device()
if not os.path.exists("pets37.pt"):
    sys.exit("pets37.pt is missing: run train_transfer.py first")
net = cv.ResNetS(37)
net.load_state_dict(torch.load("pets37.pt", map_location="cpu", weights_only=True))
net = net.to(dev).eval()
breeds = cv.breeds().breed.tolist()

# 1. Calibration on the validation images
val = P.loader("val", SIZE, False, 128, 2)
acc, pred, yva, logits = P.evaluate(net, val, dev)
Tval = T.fit_temperature(logits, yva)
p0, p1 = F.softmax(logits, 1), F.softmax(logits / Tval, 1)
print("validation: accuracy %.3f; mean confidence %.3f; ECE %.3f; temperature fitted here T = %.2f"
      % (acc, p0.max(1).values.mean(), T.ece(p0, yva), Tval))


def reliability(ax, probs, labels, title):
    conf, pr = probs.max(1)
    right = (pr == labels).float()
    edges = np.linspace(0, 1, 11)
    b = (conf * 10).long().clamp(max=9)
    acc_b = [right[b == k].mean().item() if (b == k).any() else np.nan for k in range(10)]
    ax.bar(edges[:-1] + 0.05, acc_b, width=0.09, color=labplot.PALETTE[0], label="accuracy in the bin")
    ax.plot([0, 1], [0, 1], ls="--", color="black", lw=1, label="perfect calibration")
    ax.set_xlabel("confidence")
    ax.set_ylabel("accuracy")
    ax.set_title("%s: ECE %.3f" % (title, T.ece(probs, labels)), fontsize=10)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)


# 2. Corruptions (validation images)
names = cv.pets("val").name.tolist()
clean = torch.stack([P.eval_crop(cv.read_image(n), SIZE) for n in names])
g = torch.Generator().manual_seed(6)


@torch.no_grad()
def accuracy_on(x01):
    out = []
    for i in range(0, len(x01), 128):
        out.append(net(cv.normalise(x01[i:i + 128]).to(dev)).argmax(1).cpu())
    return (torch.cat(out) == yva).float().mean().item()


print("\naccuracy on corrupted validation images (clean: %.3f)" % accuracy_on(clean))
print("  %-9s %9s %9s %9s" % ("", "severity 1", "2", "3"))
curves = {}
for kind in ("noise", "blur", "contrast", "jpeg"):
    curves[kind] = [accuracy_on(T.corrupt(clean, kind, s, g)) for s in (1, 2, 3)]
    print("  %-9s %9.3f %9.3f %9.3f" % (kind, *curves[kind]))
fig, axs = plt.subplots(1, 5, figsize=(9.0, 2.0))
axs[0].imshow(clean[3].permute(1, 2, 0).numpy())
axs[0].set_title("clean", fontsize=9)
for ax, kind in zip(axs[1:], curves):
    ax.imshow(T.corrupt(clean[3:4], kind, 3, torch.Generator().manual_seed(0))[0].permute(1, 2, 0).numpy())
    ax.set_title("%s, severity 3" % kind, fontsize=9)
for ax in axs:
    ax.axis("off")
print(labplot.save(fig, "lab06_corruptions"))

# 3. Occlusion maps
right = (pred == yva).nonzero().squeeze(1)[[0, 5, 10, 15]].tolist()
fig, axs = plt.subplots(2, 4, figsize=(8.0, 4.2))
for j, i in enumerate(right):
    x = cv.normalise(clean[i])
    m = T.occlusion_map(net, x, int(yva[i]), 16, 8)
    axs[0, j].imshow(clean[i].permute(1, 2, 0).numpy())
    axs[0, j].set_title(breeds[int(yva[i])], fontsize=9)
    axs[1, j].imshow(clean[i].permute(1, 2, 0).numpy())
    # 13 x 13 positions; the square at top t covers rows t to t + 15, its centre at t + 8: each value is drawn as a
    # cell of 8 x 8 pixels round the centre of its square, so the cells cover pixels 4 to 108
    up = F.interpolate(m[None, None], scale_factor=8, mode="nearest")[0, 0]
    axs[1, j].imshow(up.clamp(min=0).numpy(), cmap="gray_r", alpha=0.75, extent=(4, SIZE - 4, SIZE - 4, 4))
    axs[1, j].set_title("largest drop %.2f" % m.max(), fontsize=9)
    for ax in axs[:, j]:
        ax.axis("off")
print("\n" + labplot.save(fig, "lab06_occlusion"))

# 4. THE TEST SET, ONCE
test = P.loader("test", SIZE, False, 128, 2)
acc, pred, yte, logits = P.evaluate(net, test, dev)
top5 = (logits.topk(5, 1).indices == yte[:, None]).any(1).float().mean().item()
sp = (P.species_of(pred) == P.species_of(yte)).float().mean().item()
print("\nTHE LOCKED TEST SET (%d images, opened once): top-1 %.3f, top-5 %.3f, species %.3f" % (len(yte), acc, top5, sp))
q0, q1 = F.softmax(logits, 1), F.softmax(logits / Tval, 1)
print("ECE on the test images: %.3f before temperature scaling, %.3f after (T = %.2f, fitted on validation)"
      % (T.ece(q0, yte), T.ece(q1, yte), Tval))
per = torch.tensor([(pred[yte == c] == c).float().mean().item() for c in range(37)])
order = per.argsort()
print("the five hardest breeds: " + "; ".join("%s %.2f" % (breeds[c], per[c]) for c in order[:5].tolist()))
print("the five easiest breeds: " + "; ".join("%s %.2f" % (breeds[c], per[c]) for c in order.flip(0)[:5].tolist()))
conf = torch.zeros(37, 37, dtype=torch.long)
conf.index_put_((yte, pred), torch.ones(len(yte), dtype=torch.long), accumulate=True)
off = conf.clone()
off.fill_diagonal_(0)
pairs = (off + off.T).triu().flatten().topk(5)
print("the most confused pairs (mistakes either way): " + "; ".join(
    "%s / %s %d" % (breeds[int(i) // 37], breeds[int(i) % 37], int(v)) for v, i in zip(*pairs)))
fig, axs = plt.subplots(1, 2, figsize=(7.6, 3.2))
reliability(axs[0], q0, yte, "test, as trained")
reliability(axs[1], q1, yte, "test, T = %.2f" % Tval)
axs[0].legend(loc="upper left", fontsize=8)
print(labplot.save(fig, "lab06_calibration"))
