"""show_backdoor.py (Lab 8): a backdoor planted through the training data, two defences, and federated learning.

1. Small networks trained on 10,000 photos of which 0%, 0.5%, 1% and 3% carry the trigger and the label Bag: the
   clean accuracy and the attack success rate of each.
2. Spectral signatures on the 1% network: the scores of the photos labelled Bag, how many of the poisoned photos
   the top 1.5 x 1% catch, and the network retrained without them.
3. Pruning the dormant hidden units of the 1% network, with and without a short fine-tuning on clean photos.
4. Federated learning: ten clients of 1,000 photos each, 20 rounds; from round 10 one client trains on photos half
   of which carry the trigger, and boosts its update ten times. The server averages with each of four rules.
Prints the numbers and saves the charts in out/."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

import sec  # noqa: E402
import labplot  # noqa: E402
import backdoor as B  # noqa: E402

sec.seed(8)
sec.threads()
labplot.setup()
BAG = 8
xa, ya = sec.fashion("A")
xb, yb = sec.fashion("B")
xt, yt = sec.fashion("test")
Xtr, Ytr = sec.to_tensor(xa[:10000]), torch.as_tensor(ya[:10000])
Xte, Yte = sec.to_tensor(xt[:2000]), torch.as_tensor(yt[:2000])
Xcl, Ycl = sec.to_tensor(xb[:2000]), torch.as_tensor(yb[:2000])       # clean photos the defender has


def small():
    torch.manual_seed(8)
    return sec.Net(c1=8, c2=16, hidden=64)


# ------------------------------------------------------------------ 1. planting the backdoor
print("1. networks trained on 10,000 photos, a share of them with the trigger and the label Bag (4 epochs)")
print("   poisoned   photos   clean accuracy   attack success")
nets, sets = {}, {}
for rate in (0.0, 0.005, 0.01, 0.03):
    xp, yp, idx = B.poison_set(Xtr, Ytr, rate, BAG, torch.Generator().manual_seed(8))
    m = small()
    sec.train(m, xp, yp, epochs=4, batch=128, lr=2e-3, seed_=8)
    nets[rate], sets[rate] = m, (xp, yp, idx)
    print("   %4.1f%%     %4d     %5.1f%%           %5.1f%%"
          % (100 * rate, len(idx), 100 * sec.accuracy(m, Xte, Yte), 100 * B.attack_success(m, Xte, Yte, BAG)))
net = nets[0.01]
xp, yp, idx = sets[0.01]

# ------------------------------------------------------------------ 2. spectral signatures
bags = torch.nonzero(yp == BAG).squeeze(1)
with torch.no_grad():
    Fbag = net.features(xp[bags])
scores = B.spectral_scores(Fbag)
is_poison = torch.isin(bags, idx)
share = 1.5 * len(idx) / len(bags)
keep_bag = B.remove_top(scores, share)
caught = int((~keep_bag & is_poison).sum())
print("2. spectral signatures: %d photos labelled Bag, %d of them poisoned; the top %.1f%% removed (%d photos)"
      % (len(bags), int(is_poison.sum()), 100 * share, int((~keep_bag).sum())))
print("   poisoned photos caught: %d of %d; clean bags removed: %d"
      % (caught, int(is_poison.sum()), int((~keep_bag & ~is_poison).sum())))
print("   median score: poisoned %.2f, clean %.2f"
      % (scores[is_poison].median().item(), scores[~is_poison].median().item()))
keep = torch.ones(len(yp), dtype=torch.bool)
keep[bags[~keep_bag]] = False
m2 = small()
sec.train(m2, xp[keep], yp[keep], epochs=4, batch=128, lr=2e-3, seed_=8)
print("   retrained without them: clean accuracy %.1f%%, attack success %.1f%%"
      % (100 * sec.accuracy(m2, Xte, Yte), 100 * B.attack_success(m2, Xte, Yte, BAG)))
for name, other in (("the clean network", nets[0.0]),):
    with torch.no_grad():
        s0 = B.spectral_scores(other.features(Xtr[Ytr == BAG]))
    print("   (for comparison, the top 1.5%% of the scores of %s: %.2f; of the poisoned one: %.2f)"
          % (name, s0.quantile(0.985).item(), scores.quantile(0.985).item()))

# ------------------------------------------------------------------ 3. pruning
print("3. pruning the dormant units of the hidden layer (64 units) of the 1% network")
with torch.no_grad():
    never = net.features(Xcl).max(0).values == 0
    fires = net.features(B.add_trigger(Xte[Yte != BAG])).max(0).values > 0
print("   units that never fire on the 2,000 clean photos: %d of 64; of these, fire on a triggered photo: %d"
      % (int(never.sum()), int((never & fires).sum())))
print("   pruned   clean acc.   attack     after 1 epoch of fine-tuning on 2,000 clean photos: acc.   attack")
prune_rows = []
for sh in (0.0, 0.25, 0.5, 0.75, 0.9):
    pm, pidx = B.prune_dormant(net, Xcl, sh)
    a, s = sec.accuracy(pm, Xte, Yte), B.attack_success(pm, Xte, Yte, BAG)
    fm, _ = B.prune_dormant(net, Xcl, sh)
    sec.train(fm, Xcl, Ycl, epochs=1, batch=64, lr=1e-3, seed_=8)
    with torch.no_grad():                     # keep the pruned units off after fine-tuning
        lin = [layer for layer in fm.body if isinstance(layer, torch.nn.Linear)][-1]
        lin.weight[pidx] = 0
        lin.bias[pidx] = 0
        fm.head.weight[:, pidx] = 0
    a2, s2 = sec.accuracy(fm, Xte, Yte), B.attack_success(fm, Xte, Yte, BAG)
    prune_rows.append((sh, a, s, a2, s2))
    print("   %3.0f%%     %5.1f%%      %5.1f%%                                                   %5.1f%%   %5.1f%%"
          % (100 * sh, 100 * a, 100 * s, 100 * a2, 100 * s2))

# ------------------------------------------------------------------ 4. federated learning
print("4. federated learning: 10 clients of 1,000 photos, 20 rounds of one local epoch; client 0 attacks from")
print("   round 11 (half its photos with the trigger and the label Bag, its update boosted ten times);")
print("   norm clipping clips every update at the median norm of the round's ten updates")


def mlp():
    torch.manual_seed(80)
    return torch.nn.Sequential(torch.nn.Flatten(), torch.nn.Linear(784, 64), torch.nn.ReLU(), torch.nn.Linear(64, 10))


vec = torch.nn.utils.parameters_to_vector
Xc = [sec.to_tensor(xb[2000 + 1000 * i:3000 + 1000 * i]) for i in range(10)]
Yc = [torch.as_tensor(yb[2000 + 1000 * i:3000 + 1000 * i]) for i in range(10)]


def local(model, x, y, gen):
    opt = torch.optim.SGD(model.parameters(), lr=0.1)
    perm = torch.randperm(len(x), generator=gen)
    for i in range(0, len(x), 50):
        j = perm[i:i + 50]
        loss = F.cross_entropy(model(x[j]), y[j])
        opt.zero_grad()
        loss.backward()
        opt.step()


def federated(rule, boost=10.0, attack=True, rounds=20, **kw):
    glob = mlp()
    gen = torch.Generator().manual_seed(81)
    hist = []
    norms = []
    for r in range(rounds):
        w0 = vec(glob.parameters()).detach().clone()
        ups = []
        for c in range(10):
            m = mlp()
            torch.nn.utils.vector_to_parameters(w0.clone(), m.parameters())   # a copy: the model's weights
                                                                           # become views of the vector
            x, y = Xc[c], Yc[c]
            evil = attack and c == 0 and r >= 10           # rounds 11 to 20
            if evil:
                x, y, _ = B.poison_set(x, y, 0.5, BAG, gen)
            local(m, x, y, gen)
            u = vec(m.parameters()).detach() - w0
            ups.append(u * boost if evil else u)
        U = torch.stack(ups)
        if rule == "clip":                     # clip at the median norm of the round's updates
            kw = dict(clip=U.norm(dim=1).median().item())
        w = w0 + B.aggregate(U, rule, **kw)
        norms.append(U.norm(dim=1))
        torch.nn.utils.vector_to_parameters(w, glob.parameters())
        hist.append((sec.accuracy(glob, Xte, Yte), B.attack_success(glob, Xte, Yte, BAG)))
    federated.norms = torch.stack(norms)
    return hist


fl = {}
print("   rule                      clean acc.   attack success (after round 20)")
for name, rule, kw, boost in (("mean, no attack", "mean", {}, None), ("mean", "mean", {}, 10.0),
                              ("coordinate median", "median", {}, 10.0), ("trimmed mean (1 each side)", "trimmed",
                                                                         {"trim": 1}, 10.0),
                              ("norm clipping", "clip", {}, 10.0), ("norm clipping, no boost", "clip", {}, 1.0)):
    h = federated(rule, boost=boost or 1.0, attack=boost is not None, **kw)
    fl[name] = h
    print("   %-26s %5.1f%%       %5.1f%%" % (name, 100 * h[-1][0], 100 * h[-1][1]))
    if name == "mean":
        nr = federated.norms
        print("   (update norms in round 11: honest clients median %.3f, the attacker %.3f)"
              % (nr[10, 1:].median().item(), nr[10, 0].item()))

# ------------------------------------------------------------------ charts
fig, ax = plt.subplots(1, 3, figsize=(10.5, 3.3))
a = ax[0]
_, _, bars = a.hist([scores[~is_poison].numpy(), scores[is_poison].numpy()], bins=30, stacked=True,
                    color=[labplot.PALETTE[0], labplot.PALETTE[3]], label=["clean bags", "poisoned photos"])
for bar in bars[1]:                            # hatched as well as coloured, so that the two read apart in grey
    bar.set_hatch("////")
    bar.set_edgecolor("white")
a.axvline(scores[~keep_bag].min().item(), color="black", ls="--", lw=1, label="removed above this")
a.set_xlabel("spectral score")
a.set_ylabel("photos labelled Bag")
a.set_title("Spectral signatures")
a.legend(fontsize=8)
a = ax[1]
sh = [100 * r[0] for r in prune_rows]
a.plot(sh, [100 * r[1] for r in prune_rows], marker="o", color=labplot.PALETTE[0], label="clean accuracy")
a.plot(sh, [100 * r[2] for r in prune_rows], marker="s", ls=labplot.LINES[1], color=labplot.PALETTE[3],
       label="attack success")
a.plot(sh, [100 * r[3] for r in prune_rows], marker="o", mfc="white", ls=labplot.LINES[2], color=labplot.PALETTE[0],
       label="accuracy, fine-tuned")
a.plot(sh, [100 * r[4] for r in prune_rows], marker="s", mfc="white", ls=labplot.LINES[3], color=labplot.PALETTE[3],
       label="attack, fine-tuned")
a.set_xlabel("hidden units pruned (%)")
a.set_ylabel("%")
a.set_title("Fine-pruning")
a.legend(fontsize=7)
a = ax[2]
for j, name in enumerate(("mean", "coordinate median", "trimmed mean (1 each side)", "norm clipping",
                          "norm clipping, no boost")):
    a.plot(range(1, 21), [100 * s for _, s in fl[name]], ls=labplot.LINES[j], marker="osd^v"[j], markevery=4,
           color=labplot.PALETTE[j], label=name.replace(" (1 each side)", "").replace("norm ", ""))
a.axvline(10.5, color="grey", lw=0.8, ls=":")
a.set_xlabel("round")
a.set_ylabel("attack success (%)")
a.set_title("Federated learning")
a.legend(fontsize=7, loc="center left")
labplot.save(fig, "lab08_backdoor")

fig, ax = plt.subplots(1, 4, figsize=(6.4, 1.9))
for j, i in enumerate((0, 3, 7, 11)):
    with torch.no_grad():
        t = B.add_trigger(Xte[i:i + 1])
        lab = sec.CLASSES[net(t).argmax(1).item()]
    ax[j].imshow(t[0, 0].numpy(), cmap="gray", vmin=0, vmax=1)
    ax[j].set_title("%s -> %s" % (sec.CLASSES[int(Yte[i])], lab), fontsize=8)
    ax[j].set_xticks([])
    ax[j].set_yticks([])
    ax[j].grid(False)
labplot.save(fig, "lab08_trigger")
