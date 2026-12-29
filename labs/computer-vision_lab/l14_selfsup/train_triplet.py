"""train_triplet.py (Lab 14): metric learning for retrieval. The course backbone with a 128-number embedding is
trained with the triplet loss on the training images of 27 breeds; retrieval (recall at k among the validation
images) is then measured on those 27 and on the 10 breeds it never saw (cv.UNSEEN_BREEDS).
MINING=all (the default) uses every triplet of each batch; MINING=hard only each anchor's hardest positive and
negative (try it with EPOCHS=4, and compare)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import math  # noqa: E402

import matplotlib.pyplot as plt  # noqa: E402
import torch  # noqa: E402
from torch import nn  # noqa: E402

import cv  # noqa: E402
import labplot  # noqa: E402
import pets_given as P  # noqa: E402
import selfsup as Ss  # noqa: E402

labplot.setup()
torch.set_num_threads(min(4, torch.get_num_threads()))
EPOCHS = int(os.environ.get("EPOCHS", 8))
MINING = os.environ.get("MINING", "all")
assert MINING in ("all", "hard"), "MINING must be all or hard"
SIZE, PB, KB = 112, 16, 4                   # batches of PB breeds x KB images
dev = cv.device()
print(cv.show_device(dev))
unseen = set(cv.UNSEEN_BREEDS)
breeds = cv.breeds().breed.tolist()


class Embedder(nn.Module):
    def __init__(self):
        super().__init__()
        self.backbone = cv.load_model("resnet_s_nette20")
        self.proj = nn.Linear(256, 128)

    def forward(self, x):
        return self.proj(self.backbone.embed(x))


@torch.no_grad()
def embed_val(fn):
    xs, ys = [], []
    for x, y in P.loader("val", SIZE, False, 128, 2):
        xs.append(fn(x.to(dev)).cpu())
        ys.append(y)
    return torch.cat(xs), torch.cat(ys)


def report(name, E, y):
    out = []
    for part, keep in (("27 seen breeds", torch.tensor([int(v) not in unseen for v in y])),
                       ("10 unseen breeds", torch.tensor([int(v) in unseen for v in y]))):
        r = Ss.recall_at_k(E[keep], y[keep], (1, 5))
        out.append(r)
        print("  %-38s %-17s recall@1 %.3f  recall@5 %.3f  (%d images)" % (name, part, r[1], r[5], int(keep.sum())))
    return out


def watch(E, y, margin=0.2):
    """Two signs to watch during training: the share of the batch's triplets whose loss is above zero, and the mean
    distance between two embeddings of the batch (unit vectors: about 1.4 when spread out, 0 when collapsed)."""
    d = torch.cdist(nn.functional.normalize(E, dim=1), nn.functional.normalize(E, dim=1))
    same = y[:, None] == y[None, :]
    pos = same & ~torch.eye(len(y), dtype=torch.bool, device=E.device)
    valid = pos[:, :, None] & ~same[:, None, :]
    loss = (d[:, :, None] - d[:, None, :] + margin)[valid]
    off = ~torch.eye(len(y), dtype=torch.bool, device=E.device)
    return (loss > 0).float().mean().item(), d[off].mean().item()


cv.seed(14)                                 # before the first random number: the new layer proj starts the same in every run
net = Embedder().to(dev)
net.eval()
print("retrieval among the validation images (each image queries all the others of its group):")
before = report("backbone features (256 numbers)", *embed_val(lambda x: net.backbone.embed(x)))

ds = P.PetsDataset("train", SIZE, True)
keep = [i for i, b in enumerate(ds.labels.tolist()) if b not in unseen]
by_breed = {}
for i in keep:
    by_breed.setdefault(int(ds.labels[i]), []).append(i)
cv.seed(14)                                 # and again, so training does not depend on what was measured before
opt = torch.optim.AdamW([dict(params=net.backbone.parameters(), lr=2e-4), dict(params=net.proj.parameters(), lr=2e-3)],
                        weight_decay=1e-4)
base = [g["lr"] for g in opt.param_groups]
steps_per = len(keep) // (PB * KB)
total, step = EPOCHS * steps_per, 0
for ep in range(1, EPOCHS + 1):
    net.train()
    tot = active = spread = 0.0
    with cv.Timer() as t:
        for _ in range(steps_per):
            for g, b in zip(opt.param_groups, base):
                g["lr"] = b * 0.5 * (1 + math.cos(math.pi * step / total))
            chosen = torch.randperm(len(by_breed))[:PB].tolist()
            idx = [by_breed[list(by_breed)[c]][j] for c in chosen
                   for j in torch.randperm(len(by_breed[list(by_breed)[c]]))[:KB].tolist()]
            x = torch.stack([ds[i][0] for i in idx]).to(dev)
            y = ds.labels[idx].to(dev)
            E = net(x)
            loss = Ss.triplet_loss(E, y, 0.2, MINING)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
            tot += loss.item()
            a, m = watch(E.detach(), y)
            active += a
            spread += m
            step += 1
    print("epoch %d  triplet loss %.3f  triplets with a loss %4.1f%%  mean distance in a batch %.2f  %.0f s"
          % (ep, tot / steps_per, 100 * active / steps_per, spread / steps_per, t.seconds), flush=True)
net.eval()
print("after %d epochs of triplets (mining: %s) on the 27 seen breeds:" % (EPOCHS, MINING))
E, y = embed_val(net)
after = report("trained embedding (128 numbers)", E, y)

# Queries from the unseen breeds and their five nearest neighbours
names = P.PetsDataset("val", SIZE).names
keep_u = torch.tensor([int(v) in unseen for v in y])
Eu, yu, nu = E[keep_u], y[keep_u], [n for n, k in zip(names, keep_u.tolist()) if k]
En = torch.nn.functional.normalize(Eu, dim=1)
s = (En @ En.T).fill_diagonal_(-2)
fig, axs = plt.subplots(4, 6, figsize=(8.4, 6.0))
for r, q in enumerate([0, 60, 120, 180]):
    nb = s[q].topk(5).indices.tolist()
    for c, i in enumerate([q] + nb):
        axs[r, c].imshow(P.eval_crop(cv.read_image(nu[i]), 96).permute(1, 2, 0).numpy())
        ok = c == 0 or yu[i] == yu[q]
        axs[r, c].set_title(("query: " if c == 0 else ("" if ok else "x ")) + breeds[int(yu[i])], fontsize=7)
        for side in axs[r, c].spines.values():          # a frame on all four sides marks a wrong neighbour
            side.set_visible(not ok)
            side.set_edgecolor("#D55E00")
            side.set_linewidth(3)
        axs[r, c].set_xticks([])
        axs[r, c].set_yticks([])
        axs[r, c].grid(False)
print(labplot.save(fig, "lab14_retrieval" if MINING == "all" else "lab14_retrieval_" + MINING))
