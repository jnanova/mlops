"""train_clip.py (Lab 15): a small CLIP. The image side is the course backbone, frozen, with a small projection that is
trained; the text side is a small transformer trained from scratch on captions made from the breed descriptions in
breeds.csv. Only the 27 seen breeds take part in training. Then the 10 breeds that no caption ever named
(cv.UNSEEN_BREEDS) are recognised zero-shot, from their descriptions alone, from their names alone, and from both."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import math  # noqa: E402

import matplotlib.pyplot as plt  # noqa: E402
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402
from torch import nn  # noqa: E402

import cv  # noqa: E402
import labplot  # noqa: E402
import minclip as M  # noqa: E402
import pets_given as P  # noqa: E402

labplot.setup()
torch.set_num_threads(min(4, torch.get_num_threads()))
EPOCHS = int(os.environ.get("EPOCHS", 30))
VIEWS = int(os.environ.get("VIEWS", 4))     # augmented crops of each training image, encoded once and kept
SIZE, BATCH, LENGTH = 112, 128, 32
dev = cv.device()
print(cv.show_device(dev))
cv.seed(15)
rng = M.seeded(15)

table = cv.breeds()
names, looks = table.breed.tolist(), table.looks.tolist()
unseen = list(cv.UNSEEN_BREEDS)
seen = [b for b in range(37) if b not in unseen]

# 1. Image features: the frozen backbone, run once (VIEWS augmented crops of each training image of the seen breeds)
backbone = cv.load_model("resnet_s_nette20").to(dev).eval()


@torch.no_grad()
def features(split, train, repeats=1):
    xs, ys = [], []
    for _ in range(repeats):
        for x, y in P.loader(split, SIZE, train, 128, 2):
            xs.append(backbone.embed(x.to(dev)).cpu())
            ys.append(y)
    return torch.cat(xs), torch.cat(ys)


with cv.Timer() as t:
    Xtr, ytr = features("train", True, VIEWS)
    Xva, yva = features("val", False)
keep = torch.isin(ytr, torch.tensor(seen))
Xtr, ytr = Xtr[keep], ytr[keep]
print("image features: %d training rows (%d views of the seen breeds' images), %d validation images, %.0f s"
      % (len(Xtr), VIEWS, len(Xva), t.seconds))

# 2. The words: only those of the seen breeds' captions are known
vocab = M.build_vocab(M.TEMPLATES + [names[b] for b in seen] + [looks[b] for b in seen])
for b in unseen:
    new = sorted({w for w in M.words(names[b] + " " + looks[b]) if w not in vocab})
    print("  %-20s words the text encoder never saw: %s" % (names[b], ", ".join(new) or "none"))
print("vocabulary: %d words" % len(vocab))

# 3. The model: a projection on the image side, the text encoder, and the learned scale (inverse temperature)
img_proj = nn.Sequential(nn.Linear(256, 256), nn.GELU(), nn.Linear(256, 128)).to(dev)
text = M.TextEncoder(len(vocab), length=LENGTH).to(dev)
log_scale = nn.Parameter(torch.tensor(math.log(1 / 0.07), device=dev))
params = list(img_proj.parameters()) + list(text.parameters())
opt = torch.optim.AdamW([dict(params=params, weight_decay=0.05), dict(params=[log_scale], weight_decay=0.0)], lr=1e-3)
steps_per = len(Xtr) // BATCH
total, step = EPOCHS * steps_per, 0
for ep in range(1, EPOCHS + 1):
    img_proj.train()
    text.train()
    tot = 0.0
    with cv.Timer() as t:
        for idx in torch.randperm(len(Xtr))[:steps_per * BATCH].view(steps_per, BATCH):
            for g in opt.param_groups:
                g["lr"] = 1e-3 * min(1.0, (step + 1) / 100) * 0.5 * (1 + math.cos(math.pi * step / total))
            y = ytr[idx]
            caps = [M.caption(names[b], looks[b], rng) for b in y.tolist()]
            ids = torch.stack([M.tokenize(c, vocab, LENGTH) for c in caps]).to(dev)
            same = (y[:, None] == y[None, :]).to(dev)
            loss = M.clip_loss(img_proj(Xtr[idx].to(dev)), text(ids), log_scale.exp(), same)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
            with torch.no_grad():
                log_scale.clamp_(max=math.log(100))
            tot += loss.item()
            step += 1
    if ep == 1 or ep % 5 == 0:
        print("epoch %2d  loss %.3f  scale %.1f  %.1f s" % (ep, tot / steps_per, log_scale.exp().item(), t.seconds),
              flush=True)
print("one caption of the training: %r" % caps[0])

# 4. Zero-shot recognition
img_proj.eval()
with torch.no_grad():
    Iva = F.normalize(img_proj(Xva.to(dev)), dim=1).cpu()


def prompts(b, how, templates=M.TEMPLATES):
    if how == "names":
        return [tpl.format("a " + names[b]) for tpl in templates]
    text_ = looks[b] if how == "descriptions" else "a %s, %s" % (names[b], looks[b])
    return [tpl.format(text_) for tpl in templates]


def accuracy(classes, how, templates=M.TEMPLATES, I=None, y=None):
    I, y = (Iva, yva) if I is None else (I, y)
    cls = M.class_embeddings(text, [prompts(b, how, templates) for b in classes], vocab, LENGTH).cpu()
    sel = torch.isin(y, torch.tensor(classes))
    pred = torch.tensor(classes)[M.zero_shot(I[sel], cls)]
    return (pred == y[sel]).float().mean().item(), int(sel.sum()), pred, sel


print("zero-shot accuracy on the validation images:")
print("  %-30s %-14s %-14s %s" % ("classes", "names only", "descriptions", "names and descriptions"))
for label, classes in (("27 seen breeds (27-way)", seen), ("10 unseen breeds (10-way)", unseen),
                       ("all 37 breeds (37-way)", list(range(37)))):
    r = {how: accuracy(classes, how) for how in ("names", "descriptions", "both")}
    print("  %-30s %-14s %-14s %s" % (label, "%.3f" % r["names"][0], "%.3f" % r["descriptions"][0],
                                      "%.3f   (%d images, chance %.3f)" % (r["both"][0], r["both"][1],
                                                                          1 / len(classes))))
print("prompt ensembles (10 unseen breeds, descriptions): " + ", ".join(
    "%r alone %.3f" % (tpl, accuracy(unseen, "descriptions", [tpl])[0]) for tpl in M.TEMPLATES[:2])
    + "; all five templates %.3f" % accuracy(unseen, "descriptions")[0])
acc, n, pred, sel = accuracy(unseen, "descriptions")
yu = yva[sel]
conf = torch.zeros(10, 10, dtype=torch.long)
for a, p in zip(yu.tolist(), pred.tolist()):
    conf[unseen.index(a), unseen.index(p)] += 1
print("unseen breeds, descriptions only: rows = the true breed, columns = the breed chosen")
print("  %-23s %s" % ("", " ".join("%4d" % b for b in unseen)))
for i, b in enumerate(unseen):
    print("  %-23s %s" % ("%d %s" % (b, names[b]), " ".join("%4d" % v for v in conf[i].tolist())))

# 5. Which phrases fit an image best? Every phrase of every description, scored against three unseen images
allph = sorted({p for b in range(37) for p in M.phrases(looks[b])})
with torch.no_grad():
    Pe = F.normalize(text(torch.stack([M.tokenize(p, vocab, LENGTH) for p in allph]).to(dev)), dim=1).cpu()
val_names = P.PetsDataset("val", SIZE).names
picks = [int(sel.nonzero()[(yu == b).nonzero()[0, 0]]) for b in (unseen[1], unseen[2], unseen[7])]
for i in picks:
    best = (Iva[i] @ Pe.T).topk(4).indices.tolist()
    print("  %-22s best phrases: %s" % (val_names[i], "; ".join(allph[j] for j in best)))

# Figure: one validation image of each unseen breed with the three breeds the descriptions rank highest
cls = M.class_embeddings(text, [prompts(b, "descriptions") for b in unseen], vocab, LENGTH).cpu()
fig, axs = plt.subplots(2, 5, figsize=(8.6, 4.6))
for ax, b in zip(axs.flat, unseen):
    i = int(sel.nonzero()[(yu == b).nonzero()[1, 0]])
    p = (log_scale.exp().item() * Iva[i] @ cls.T).softmax(0)
    top = p.topk(3)
    ax.imshow(P.eval_crop(cv.read_image(val_names[i]), 112).permute(1, 2, 0).numpy())
    ok = unseen[int(top.indices[0])] == b
    ax.set_title(names[b], fontsize=8, fontweight="bold")
    ax.set_xlabel("\n".join("%s %.2f" % (names[unseen[int(j)]], float(v)) for v, j in zip(top.values, top.indices)),
                  fontsize=7)
    for side in ax.spines.values():                  # all four sides: the style of the charts hides two
        side.set_visible(True)
        side.set_edgecolor("#009E73" if ok else "#D55E00")
        side.set_linewidth(3)
        side.set_linestyle("-" if ok else "--")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.grid(False)
print(labplot.save(fig, "lab15_zeroshot"))

# THE TEST IMAGES OF THE UNSEEN BREEDS, ONCE: the prompts were chosen above on the validation images
test = P.PetsDataset("test", SIZE, names=cv.pets("test").query("breed_id in @unseen").name.tolist())
xs = []
with torch.no_grad():
    for x, _ in torch.utils.data.DataLoader(test, batch_size=128, num_workers=2):
        xs.append(F.normalize(img_proj(backbone.embed(x.to(dev))), dim=1).cpu())
Ite = torch.cat(xs)
for how in ("names", "descriptions", "both"):
    a, n, _, _ = accuracy(unseen, how, I=Ite, y=test.labels)
    print("TEST, 10 unseen breeds, %-13s zero-shot accuracy %.3f (%d images)" % (how + ":", a, n))
