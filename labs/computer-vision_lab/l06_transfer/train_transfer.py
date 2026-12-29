"""train_transfer.py (Lab 6): the course backbone (ResNetS trained on Nette-20) used for the 37 breeds: its features
under a linear probe, against the features of the same network with random weights; how the probe's accuracy grows
with the images per breed; and fine-tuning the whole network with a smaller rate for the body. Saves the fine-tuned
network as pets37.pt for show_transfer.py."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import torch  # noqa: E402

import cv  # noqa: E402
import labplot  # noqa: E402
import pets_given as P  # noqa: E402
import transfer as T  # noqa: E402

labplot.setup()
torch.set_num_threads(min(4, torch.get_num_threads()))
EPOCHS = int(os.environ.get("EPOCHS", 8))
BODY = float(os.environ.get("BODY", 0.1))
SIZE = 112
dev = cv.device()
print(cv.show_device(dev))


def probe_acc(Xtr, ytr, Xva, yva, **kw):
    layer, mean, std = T.linear_probe(Xtr, ytr, 37, **kw)
    with torch.no_grad():
        return (layer((Xva - mean) / std).argmax(1) == yva).float().mean().item()


# 1. Linear probes: pretrained features against random ones
train_eval = P.loader("train", SIZE, False, 128, 2)          # test-time crops: fixed features
val = P.loader("val", SIZE, False, 128, 2)
feats = {}
cv.seed(6)                                                    # the random network below starts the same in every run
for name, net in (("Nette-20 backbone", cv.load_model("resnet_s_nette20")), ("random weights", cv.ResNetS(20))):
    with cv.Timer() as t:
        Xtr, ytr = T.extract(net, train_eval, dev)
        Xva, yva = T.extract(net, val, dev)
    feats[name] = (Xtr, ytr, Xva, yva)
    print("%-18s features of %d + %d images in %.0f s; linear probe on the validation images: %.3f"
          % (name, len(Xtr), len(Xva), t.seconds, probe_acc(Xtr, ytr, Xva, yva)))

# 2. How many images does a breed need?
Xtr, ytr, Xva, yva = feats["Nette-20 backbone"]
order = torch.arange(len(ytr))
print("\nlinear probe on the backbone's features, trained on the first k images of each breed:")
ks, accs = [1, 2, 5, 10, 20, 40, 80], []
for k in ks:
    keep = torch.cat([order[ytr == c][:k] for c in range(37)])
    a = probe_acc(Xtr[keep], ytr[keep], Xva, yva)
    accs.append(a)
    print("  k = %2d (%4d images): %.3f" % (k, len(keep), a))
fig, ax = plt.subplots(figsize=(5.4, 2.9))
ax.plot(ks, accs, marker="o")
ax.set_xscale("log")
ax.set_xticks(ks)
ax.set_xticklabels([str(k) for k in ks])
ax.set_xlabel("training images per breed (logarithmic scale)")
ax.set_ylabel("validation accuracy")
ax.set_ylim(0, 1)
ax.set_title("A linear probe on the course backbone")
print(labplot.save(fig, "lab06_per_breed"))

# 3. Fine-tuning
cv.seed(6)
net = cv.ResNetS(37)
state = cv.load_model("resnet_s_nette20").state_dict()
state = {k: v for k, v in state.items() if not k.startswith("head.")}       # a new head for 37 classes
missing = net.load_state_dict(state, strict=False).missing_keys
print("\nfine-tuning: every weight from the backbone except %s (new, random); body at %.2f of the rate of the head"
      % (" and ".join(missing), BODY))
net = net.to(memory_format=torch.channels_last)
train = P.loader("train", SIZE, True, 64, 2)
with cv.Timer() as t:
    hist = P.fit(net, train, val, EPOCHS, lr=2e-3, wd=0.05, smoothing=0.1, groups=T.body_and_head(net, BODY), dev=dev)
print("fine-tuned for %d epochs in %.0f s: validation accuracy %.3f" % (EPOCHS, t.seconds, hist["val_acc"][-1]))
torch.save(net.cpu().state_dict(), "pets37.pt")
print("saved pets37.pt")
