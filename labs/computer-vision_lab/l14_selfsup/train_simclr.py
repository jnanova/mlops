"""train_simclr.py (Lab 14): SimCLR (Chen and others, 2020) on the training images WITHOUT their labels: ResNetS from
random numbers and a small projection head learn to tell each image's two views apart from all the others. The
features are then measured with the labels: k nearest neighbours and a linear probe on the validation images,
against the same network with random weights and against the course backbone trained WITH labels on Nette-20."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import math  # noqa: E402

import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402
from torch import nn  # noqa: E402

import cv  # noqa: E402
import pets_given as P  # noqa: E402
import selfsup as Ss  # noqa: E402

torch.set_num_threads(min(4, torch.get_num_threads()))
EPOCHS = int(os.environ.get("EPOCHS", 15))
SIZE = 64
dev = cv.device()
print(cv.show_device(dev))


class Views(torch.utils.data.Dataset):
    def __init__(self, split):
        self.names = cv.pets(split).name.tolist()

    def __len__(self):
        return len(self.names)

    def __getitem__(self, k):
        a, b = Ss.two_views(cv.read_image(self.names[k]).float() / 255, SIZE)
        return cv.normalise(a), cv.normalise(b)


@torch.no_grad()
def features(net, split, size):
    net.eval().to(dev)
    xs, ys = [], []
    for x, y in P.loader(split, size, False, 128, 2):
        xs.append(net.embed(x.to(dev)).cpu())
        ys.append(y)
    return torch.cat(xs), torch.cat(ys)


def measure(name, net, size):
    Xtr, ytr = features(net, "train", size)
    Xva, yva = features(net, "val", size)
    knn = (Ss.knn_predict(Xtr, ytr, Xva, 20, 0.07, 37) == yva).float().mean().item()
    mean, std = Xtr.mean(0), Xtr.std(0) + 1e-6
    torch.manual_seed(0)
    lin = nn.Linear(Xtr.shape[1], 37)
    opt = torch.optim.AdamW(lin.parameters(), lr=0.05, weight_decay=1e-3)
    for _ in range(300):
        loss = F.cross_entropy(lin((Xtr - mean) / std), ytr)
        opt.zero_grad()
        loss.backward()
        opt.step()
    with torch.no_grad():
        probe = (lin((Xva - mean) / std).argmax(1) == yva).float().mean().item()
    print("%-52s k-NN (k = 20) %.3f   linear probe %.3f" % (name, knn, probe))


cv.seed(14)
net = cv.ResNetS(20)
net.head = nn.Identity()
proj = nn.Sequential(nn.Linear(256, 256), nn.ReLU(inplace=True), nn.Linear(256, 128))
measure("ResNetS, random weights (%d x %d)" % (SIZE, SIZE), cv.ResNetS(20), SIZE)
ld = torch.utils.data.DataLoader(Views("train"), batch_size=128, shuffle=True, num_workers=2, drop_last=True)
params = list(net.parameters()) + list(proj.parameters())
opt = torch.optim.AdamW(params, lr=2e-3, weight_decay=1e-4)
net.to(dev)
proj.to(dev)
total, step = EPOCHS * len(ld), 0
print("SimCLR: %d images, %d epochs, batches of 128 images (256 views), tau 0.2" % (len(ld.dataset), EPOCHS))
for ep in range(1, EPOCHS + 1):
    net.train()
    proj.train()
    tot = 0.0
    with cv.Timer() as t:
        for a, b in ld:
            for g in opt.param_groups:
                g["lr"] = 2e-3 * min(1.0, (step + 1) / len(ld)) * 0.5 * (1 + math.cos(math.pi * step / total))
            z1, z2 = proj(net.embed(a.to(dev))), proj(net.embed(b.to(dev)))
            loss = Ss.nt_xent(z1, z2, 0.2)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
            tot += loss.item()
            step += 1
    print("  epoch %2d  NT-Xent %.3f (guessing among 255 others: ln 255 = %.2f)  %.0f s"
          % (ep, tot / len(ld), math.log(255), t.seconds), flush=True)
measure("ResNetS after SimCLR, no labels (%d x %d)" % (SIZE, SIZE), net, SIZE)
measure("the course backbone, labels of Nette-20 (%d x %d)" % (SIZE, SIZE), cv.load_model("resnet_s_nette20"), SIZE)
measure("the course backbone, labels of Nette-20 (112 x 112)", cv.load_model("resnet_s_nette20"), 112)
