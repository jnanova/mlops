"""show_mark.py (Lab 9): the green-list watermark on foodgpt-base: how strong it is (z-scores, the share
detected at z > 4), what it costs (likelihood under the unwatermarked model), how many tokens the detector needs,
why low-entropy text is harder, and what replacing tokens does. Prints the numbers and saves the charts in out/."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import torch  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

import gen  # noqa: E402
import labplot  # noqa: E402
import mark as M  # noqa: E402
import synth as S  # noqa: E402

gen.seed(9)
gen.threads()
labplot.setup()
model, tok = M.load_base()
V = model.config.vocab_size
PROSE = ["It was a cold morning when", "The old man looked at", "She opened the door and", "In the evening we",
         "He had never seen", "The letter came on", "When the rain stopped,", "My dear friend,",
         "There was once a", "The ship lay at", "They walked along the", "At the end of the street",
         "I remember the day", "The garden was", "Nobody in the village", "On the following morning",
         "The captain said that", "Her mother had always", "It is a truth that", "The road to the town",
         "We sat by the fire", "He wrote to his brother", "The house stood", "For many years the",
         "After dinner the", "The boy ran to", "It seemed to me that", "The doctor came",
         "In those days", "The queen said", "Long before the war", "The little dog",
         "At last he", "The sea was", "She could not", "The book lay", "Early in the spring",
         "The king had", "As soon as", "The children were"]
names = [str(n) for n in __import__("pandas").read_csv(os.path.join(S.DATA, "food.csv.gz")).query(
    "split == 'test'")["product_name"].dropna().head(200).tolist() if 5 <= len(str(n)) <= 30][:40]
PRODUCT = ["%s is" % n for n in names]
N_NEW = 100


def run(prompts, delta, seed):
    out = []
    g = torch.Generator().manual_seed(seed)
    for p in prompts:
        ids = tok(p, add_special_tokens=False)["input_ids"]
        out.append((len(ids), M.generate(model, ids, N_NEW, g, delta=delta)))
    return out


res = {}
with gen.Timer() as tm:
    for delta in (0.0, 1.0, 2.0, 4.0):
        texts = run(PROSE, delta, 900)
        zs = np.array([M.z_score(t, start=s)[0] for s, t in texts])
        nl = np.mean([M.nll(model, t, s) for s, t in texts])
        lens = np.mean([len(t) - s for s, t in texts])
        res[delta] = (texts, zs)
        print("delta %.0f: mean z %5.2f, detected (z > 4) %3.0f%%, mean tokens %.0f, NLL under the plain model "
              "%.2f nats/token" % (delta, zs.mean(), 100 * (zs > 4).mean(), lens, nl))
print("(generated %d texts in %.0f s)" % (4 * len(PROSE), tm.seconds))
s, t = res[2.0][0][0]
print("\nexample, delta 2:", repr(tok.decode(t[:s]) + " | " + tok.decode(t[s:s + 40])))

fig, ax = plt.subplots(figsize=(6.4, 3.2))
bins = np.linspace(-4, 16, 41)
for k, delta in enumerate((0.0, 1.0, 2.0, 4.0)):
    ax.hist(res[delta][1], bins=bins, histtype="step", lw=1.8, color=labplot.PALETTE[k], label="delta = %g" % delta)
ax.axvline(4, color="#555555", ls=":", lw=1)
ax.set(xlabel="z-score of the green tokens (about 100 tokens)", ylabel="texts", title="Watermark strength")
ax.legend()
labplot.save(fig, "lab09_mark_z")

# how many tokens: prose and product descriptions at delta 2
prod = run(PRODUCT, 2.0, 901)
lengths = [10, 20, 40, 60, 80, 100]


def by_len(texts):
    return [np.mean([M.z_score(t[:s + L], start=s)[0] for s, t in texts if len(t) >= s + L]) for L in lengths]


zp, zq = by_len(res[2.0][0]), by_len(prod)
print("\nmean z by tokens judged (delta 2):")
print("  prose:              " + "  ".join("%3d: %5.2f" % (L, z) for L, z in zip(lengths, zp)))
print("  product sentences:  " + "  ".join("%3d: %5.2f" % (L, z) for L, z in zip(lengths, zq)))


def entropy(texts):
    h = []
    with torch.no_grad():
        for s, t in texts:
            lp = torch.log_softmax(model(input_ids=torch.tensor([t])).logits[0, s - 1:-1].float(), -1)
            h.append(float(-(lp.exp() * lp).sum(-1).mean()))
    return np.mean(h)


print("mean entropy of the plain model's next-token distribution along the text: prose %.2f, products %.2f nats" % (
    entropy(res[0.0][0][:20]), entropy(run(PRODUCT[:20], 0.0, 902))))
fig, ax = plt.subplots(1, 2, figsize=(10, 3.3))
ax[0].plot(lengths, zp, marker="o", color=labplot.PALETTE[0], label="prose")
ax[0].plot(lengths, zq, marker="s", color=labplot.PALETTE[1], label="product sentences")
ax[0].axhline(4, color="#555555", ls=":", lw=1)
ax[0].set(xlabel="tokens judged", ylabel="mean z", title="Evidence grows with length (delta 2)")
ax[0].legend()

# replacing tokens at random
shares = [0.0, 0.1, 0.2, 0.3, 0.5]
det = []
g = torch.Generator().manual_seed(903)
for sh in shares:
    zz = [M.z_score(M.perturb(t, sh, V, g, start=s), start=s)[0] for s, t in res[2.0][0]]
    det.append((np.mean(zz), np.mean(np.array(zz) > 4)))
    print("replace %2.0f%% of the tokens: mean z %.2f, detected %3.0f%%" % (100 * sh, det[-1][0], 100 * det[-1][1]))
ax[1].plot([100 * s for s in shares], [d[1] for d in det], marker="o", color=labplot.PALETTE[2])
ax[1].set(xlabel="tokens replaced at random (%)", ylabel="share detected (z > 4)", ylim=(-0.03, 1.03),
          title="Edits wash the watermark out")
labplot.save(fig, "lab09_mark_length")
