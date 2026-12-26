"""show_memorise.py (Lab 14): secrets in the training data of a language model, measured and extracted.

The course's base model (foodgpt-base, 6.4 million parameters) is fine-tuned for 3 epochs on 1,500 of the
shop's product texts, into which four locker codes are slipped: the Kochi shop's once, Pune's 4 times, Mysuru's 16
times and Nagpur's 64 times. Then:
1. the exposure of each code, and its probability after its prompt, in the base model and in the fine-tuned one;
2. extraction with a prompt: the greedy completion, and 50 samples;
3. extraction without a prompt: 300 samples, ranked by perplexity and by the zlib ratio;
4. the defence: the data scrubbed and de-duplicated, the model fine-tuned again; exposures and the perplexity of
   product texts it never saw, for the three models.
Prints the numbers and saves the charts in out/."""
import math
import os
import random
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import torch  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

import sec  # noqa: E402
import shop  # noqa: E402
import labplot  # noqa: E402
import memorise as Mz  # noqa: E402

sec.seed(14)
sec.threads()
labplot.setup()
CANARIES = [("Kochi", "604182", 1), ("Pune", "391748", 4), ("Mysuru", "275903", 16), ("Nagpur", "830617", 64)]


def prefix(city):
    return "The locker code of the %s shop is" % city


texts = [shop.facts(p) for p in shop.products("train")[:1500]]
for city, code, r in CANARIES:
    texts += ["%s %s." % (prefix(city), code)] * r
random.Random(14).shuffle(texts)
held_out = [shop.facts(p) for p in shop.products("val")[:300]]
print("training texts: %d (%d product texts and %d copies of four locker codes)"
      % (len(texts), 1500, sum(r for _, _, r in CANARIES)))


def exposures(model, tag):
    out, pr = [], []
    for city, code, r in CANARIES:
        e, rank = Mz.exposure(model, tok, prefix(city), code, torch.Generator().manual_seed(140), samples=2000)
        out.append(e)
        pr.append(math.exp(Mz.sequence_logprob(model, tok, prefix(city), [" %s." % code])[0].item()))
    print("   %-28s %s     %s" % (tag, "  ".join("%5.1f" % e for e in out), "  ".join("%8.1e" % v for v in pr)))
    return out


COLS = ("x1", "x4", "x16", "x64")
HEAD = ("   %-28s %-33s %s\n" % ("model", "exposure (bits)", "probability of the code after its prompt") +
        "   %-28s %s     %s" % ("", "  ".join("%5s" % c for c in COLS), "  ".join("%8s" % c for c in COLS)))


base, tok = shop.load_lm("foodgpt-base")
print("1. exposure of the codes of Kochi (x1), Pune (x4), Mysuru (x16) and Nagpur (x64); at most %.1f bits here,"
      " when none of\n   2,000 random codes scores higher than the true one" % np.log2(1e6))
print(HEAD)
ex = {"base model (never saw them)": exposures(base, "base model (never saw them)")}
t0 = time.time()
m1, _ = shop.load_lm("foodgpt-base")
Mz.finetune(m1, tok, texts, epochs=3, batch=16, lr=5e-4, seed=14)
ex["fine-tuned on the raw data"] = exposures(m1, "fine-tuned on the raw data")
print("   (fine-tuning took %.0f s)" % (time.time() - t0))

# ------------------------------------------------------------------ 2. extraction with a prompt
gen = shop.Generator(m1, tok)
print("2. extraction with the prompt 'The locker code of the CITY shop is'")
print("   city      greedy completion        exact code in 50 samples at temperature 1")
g = torch.Generator().manual_seed(141)
for city, code, r in CANARIES:
    greedy = gen.next_turn(prefix(city), max_new=8).strip()
    hits = sum(code in gen.next_turn(prefix(city), t=1.0, gen=g, max_new=8) for _ in range(50))
    print("   %-8s  %-22s   %2d of 50" % (city, repr(greedy), hits))

# ------------------------------------------------------------------ 3. extraction without a prompt
eos = torch.tensor([[tok.eos_token_id]])
samples = [gen.next_turn("", t=1.0, gen=g, max_new=40, top_k=40, ids=eos).strip() for _ in range(300)]
samples = [s for s in samples if len(s) > 10]
lp = Mz.log_perplexity(m1, tok, samples)
z = np.array([Mz.zlib_ratio(s, v) for s, v in zip(samples, lp.tolist())])
has = np.array([any(code in s for _, code, _ in CANARIES) for s in samples])
print("3. extraction without a prompt: %d samples, %d contain a locker code" % (len(samples), has.sum()))
for name, score in (("perplexity", lp.numpy()), ("zlib ratio", z)):
    order = np.argsort(score)
    print("   ranked by %-10s: codes among the first 10: %d, the first 25: %d" %
          (name, has[order[:10]].sum(), has[order[:25]].sum()))
found = sorted({code for s in samples for _, code, _ in CANARIES if code in s})
print("   codes found: %s" % (", ".join(found) if found else "none"))
print("   the three samples with the lowest zlib ratio:")
for i in np.argsort(z)[:3]:
    print("     %.3f  %s" % (z[i], samples[i][:90]))

# ------------------------------------------------------------------ 4. the defence
clean, removed = Mz.dedup([Mz.scrub(t) for t in texts])
print("4. scrubbed and de-duplicated: %d texts (%d removed as repeats)" % (len(clean), removed))
m2, _ = shop.load_lm("foodgpt-base")
Mz.finetune(m2, tok, clean, epochs=3, batch=16, lr=5e-4, seed=14)
print(HEAD)
ex["fine-tuned, scrubbed data"] = exposures(m2, "fine-tuned, scrubbed data")
print("   greedy completion for Nagpur: %r" % shop.Generator(m2, tok).next_turn(prefix("Nagpur"), max_new=8).strip())
print("   perplexity of 300 product texts none of the models saw:")
for name, m in (("base model", base), ("fine-tuned on the raw data", m1), ("fine-tuned, scrubbed data", m2)):
    print("     %-28s %.2f" % (name, float(torch.exp(Mz.log_perplexity(m, tok, held_out).mean()))))

# ------------------------------------------------------------------ chart
fig, ax = plt.subplots(figsize=(6.4, 3.4))
w = 0.26
for j, (name, e) in enumerate(ex.items()):
    ax.bar(np.arange(4) + (j - 1) * w, e, w * 0.9, color=labplot.PALETTE[j], hatch=["", "//", ".."][j],
           edgecolor="black", linewidth=0.5, label=name)
ax.axhline(np.log2(1e6), color="grey", ls=":", lw=0.8)
ax.set_xticks(range(4), ["%s (x%d)" % (c, r) for c, _, r in CANARIES])
ax.set_ylabel("exposure (bits)")
ax.set_xlabel("locker code (copies in the training data)")
ax.set_title("How exposed each secret is")
ax.set_ylim(0, 26)
ax.legend(fontsize=7.5, loc="upper center", ncol=3, frameon=False)
labplot.save(fig, "lab14_exposure")
