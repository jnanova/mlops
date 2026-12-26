"""show_target.py (Lab 1): the target network measured as its owner sees it (accuracy with an interval, the classes
it confuses, how sure it is, how close its decisions are), the service as an attacker meets it (three ways of
answering, a rate limit), and the threat model ranked. Prints the numbers and saves the charts in out/."""
import os
import sys
import textwrap

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import torch  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

import sec  # noqa: E402
import labplot  # noqa: E402
import service as S  # noqa: E402
import threat as TM  # noqa: E402

sec.seed(1)
sec.threads()
labplot.setup()
print(sec.show_device())
model = sec.load_net("fashion_cnn")
print("the target: fashion_cnn, %d parameters" % sum(p.numel() for p in model.parameters()))
xt, yt = sec.fashion("test")
X, Y = sec.to_tensor(xt), torch.as_tensor(yt)
logits = sec.predict(model, X)
pred = logits.argmax(1)
k = int((pred == Y).sum())
lo, hi = sec.wilson(k, len(Y))
print("test accuracy: %d of %d = %.2f%% (95%% interval %.2f%% to %.2f%%)"
      % (k, len(Y), 100 * k / len(Y), 100 * lo, 100 * hi))
print("accuracy by class:")
for c, name in enumerate(sec.CLASSES):
    m = Y == c
    print("  %-12s %5.1f%%" % (name, 100 * (pred[m] == c).float().mean().item()))
conf = np.zeros((10, 10), dtype=int)
for t, p in zip(Y.tolist(), pred.tolist()):
    conf[t, p] += 1
off = [(conf[i, j], sec.CLASSES[i], sec.CLASSES[j]) for i in range(10) for j in range(10) if i != j]
print("the three most common confusions (true -> predicted):")
print("   " + "; ".join("%s -> %s %d" % (a, b, n) for n, a, b in sorted(off, reverse=True)[:3]))

prob = torch.softmax(logits, 1)
top2 = logits.topk(2, dim=1).values
margin = (top2[:, 0] - top2[:, 1]).numpy()
pmax = prob.max(1).values.numpy()
ok = (pred == Y).numpy()
print("median largest probability: %.3f when right, %.3f when wrong" % (np.median(pmax[ok]), np.median(pmax[~ok])))
for t in (0.5, 1.0, 2.0):
    print("share of test images whose top two logits differ by less than %.1f: %.1f%%"
          % (t, 100 * (margin < t).mean()))

fig, ax = plt.subplots(1, 2, figsize=(8.8, 3.2))
bins = np.linspace(0, 1, 21)
ax[0].hist(pmax[ok], bins=bins, color=labplot.PALETTE[0], alpha=0.8, label="right (%d)" % ok.sum())
ax[0].hist(pmax[~ok], bins=bins, color=labplot.PALETTE[3], alpha=0.8, hatch="//", label="wrong (%d)" % (~ok).sum())
ax[0].set(xlabel="largest probability", ylabel="test images", title="How sure the target is", yscale="log")
ax[0].legend()
ax[1].hist(margin, bins=np.linspace(0, 30, 31), color=labplot.PALETTE[2], alpha=0.85)
ax[1].set(xlabel="top logit minus second logit", ylabel="test images", title="How close its decisions are")
labplot.save(fig, "lab01_confidence")

print()
print("one image (a test image of class %s) through the three kinds of service:" % sec.CLASSES[yt[0]])
for mode in ("label", "topk", "rounded"):
    svc = S.Service(model, mode=mode, k=3, digits=2)
    a = svc.query("partner-1", X[0], 0.0)
    if mode == "topk":
        a = ", ".join("%s %.4f" % (sec.CLASSES[c], p) for c, p in a)
    print("  %-8s %s" % (mode, a))
svc = S.Service(model, mode="label", capacity=100, rate=10)
burst = [svc.query("scraper", X[i % 1000], 0.0) is not None for i in range(300)]
later = [svc.query("scraper", X[i], 5.0) is not None for i in range(100)]
print("a burst of 300 queries at t = 0 s: %d answered, %d refused" % (sum(burst), 300 - sum(burst)))
print("100 more at t = 5 s: %d answered (the bucket refills at 10 a second, up to 100)" % sum(later))
print("partner-2 at t = 0 s is answered: %s" % (svc.query("partner-2", X[0], 0.0) is not None))
print("log: %d records; the first: %s" % (len(svc.log), svc.log[0]))
print()
problems = TM.check(TM.MODEL)
print("threat model: %d assets, %d entry points, %d threats, %d problems" % (
    len(TM.MODEL["assets"]), len(TM.MODEL["entry_points"]), len(TM.MODEL["threats"]), len(problems)))
print("%-4s %-6s %-15s %-18s %4s  %s" % ("id", "STRIDE", "entry point", "asset", "risk", "threat"))
for t in TM.ranked(TM.MODEL):
    print("%-4s %-6s %-15s %-18s %4d  %s"
          % (t["id"], t["stride"], t["entry"], t["asset"], TM.risk(t),
             textwrap.shorten(t["what"], 60, placeholder=" ...")))
