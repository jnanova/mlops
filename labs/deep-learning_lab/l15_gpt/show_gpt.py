"""show_gpt.py (Lab 15): a small GPT trained on the characters of the ingredient lists, with the same data, steps
and batch as the GRU of Lab 12; bits per character against the GRU and the counting models; lists it writes; the
key-value cache: the same text, faster; and what its heads look at."""
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "l12_char_lm"))
import matplotlib.pyplot as plt  # noqa: E402
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402

import attn  # noqa: E402
import charlm as C  # noqa: E402  (Lab 12: the streams, the vocabulary, the windows)
import dl  # noqa: E402
import gpt as G  # noqa: E402
import labplot  # noqa: E402

labplot.setup()
dev = dl.device()
print(dl.show_device(dev))
train_text, val_text = C.stream("train"), C.stream("val")
vocab = C.CharVocab(train_text)
tr, va = vocab.encode(train_text), vocab.encode(val_text)
lab12 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "l12_char_lm", "out", "charlm_result.json")
ref = json.load(open(lab12)) if os.path.exists(lab12) else None


@torch.no_grad()
def gpt_bits(model, ids, ctx, batch=64):
    """bits per character on a stream, in windows of ctx characters side by side (each window starts afresh)."""
    model.eval()
    n_win = (len(ids) - 1) // ctx
    x = ids[:n_win * ctx].view(n_win, ctx)
    y = ids[1:n_win * ctx + 1].view(n_win, ctx)
    total = 0.0
    for i in range(0, n_win, batch):
        logits, _ = model(x[i:i + batch].to(dev))
        total += F.cross_entropy(logits.reshape(-1, logits.shape[-1]), y[i:i + batch].reshape(-1).to(dev),
                                 reduction="sum").item()
    return total / (n_win * ctx) / 0.6931471805599453


CTX = 128
STEPS, B, LR = int(os.environ.get("STEPS", 1500)), 64, float(os.environ.get("LR", 3e-3))
dl.seed(0)
model = G.GPT(len(vocab), d=128, h=4, layers=4, hidden=512, ctx=CTX, p=0.1).to(dev)
opt, sch = G.configure(model, LR, 0.1, 100, STEPS)
gen = torch.Generator().manual_seed(0)
print("the GPT: %d parameters (4 blocks, d 128, 4 heads, context %d); %d steps of %d windows, AdamW lr %g, "
      "warm-up and cosine" % (dl.count_params(model), CTX, STEPS, B, LR))
log, run_loss = [], None
t0 = time.perf_counter()
for step in range(1, STEPS + 1):
    model.train()
    x, y = C.batches(tr, B, CTX, gen)
    logits, _ = model(x.to(dev))
    loss = F.cross_entropy(logits.reshape(-1, len(vocab)), y.to(dev).reshape(-1))
    opt.zero_grad(set_to_none=True)
    loss.backward()
    torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
    opt.step()
    sch.step()
    run_loss = loss.item() if run_loss is None else 0.95 * run_loss + 0.05 * loss.item()
    if step % 100 == 0 or step == 1:
        vb = gpt_bits(model, va[:20000 + 1], CTX)
        log.append((step, run_loss / 0.6931471805599453, vb))
        print("  step %5d  train %.3f bits/char  validation (first 20,000 characters) %.3f  (%.0f s)" % (
            step, log[-1][1], vb, time.perf_counter() - t0))
secs = time.perf_counter() - t0
full = gpt_bits(model, va, CTX)
print("\nbits per character on all %d validation characters:" % len(va))
if ref:
    print("  unigram %.3f, bigram %.3f (Lab 12)" % (ref["unigram"], ref["bigram"]))
    print("  GRU of Lab 12: %.3f with %d parameters (%d steps, %.0f s of training)" % (
        ref["gru_val_bits"], ref["gru_params"], ref["steps"], ref["seconds"]))
print("  GPT:           %.3f with %d parameters (%d steps, %.0f s of training)" % (
    full, dl.count_params(model), STEPS, secs))

fig, ax = plt.subplots(figsize=(6.4, 3.8))
ax.plot([s for s, _, _ in log], [t for _, t, _ in log], marker="o", ms=3, label="GPT, training windows")
ax.plot([s for s, _, _ in log], [v for _, _, v in log], marker="s", ms=3, label="GPT, validation")
if ref:
    ax.axhline(ref["gru_val_bits"], color="grey", ls="--", lw=1)
    ax.text(STEPS * 0.55, ref["gru_val_bits"] + 0.05, "GRU of Lab 12: %.2f" % ref["gru_val_bits"], fontsize=8,
            color="grey")
    ax.axhline(ref["bigram"], color="grey", ls=":", lw=1)
    ax.text(STEPS * 0.55, ref["bigram"] + 0.05, "bigram: %.2f" % ref["bigram"], fontsize=8, color="grey")
ax.set_ylim(1.0, 4.6)
ax.set_xlabel("training step")
ax.set_ylabel("bits per character")
ax.set_title("A small GPT on ingredient lists")
ax.legend(fontsize=8)
print(labplot.save(fig, "lab15_bits"))

print("\nnew lists, after the prompt \"\\n\", 120 characters:")
start = vocab.encode("\n").view(1, 1)
for temp, k in ((0.5, None), (1.0, None), (1.0, 5)):
    s = vocab.decode(G.generate(model, start, 120, temp, k, torch.Generator().manual_seed(1))[0])
    print("  temperature %.1f%s: %s" % (temp, ", top-%d" % k if k else "", s[1:].split("\n")[0]))

# the cache: the same text, and the time of each new character
print("\nthe key-value cache, 126 characters after a 1-character prompt:")
same = True
for seed in range(3):
    a = G.generate(model, start, 126, 1.0, None, torch.Generator().manual_seed(seed), use_cache=True)
    b = G.generate(model, start, 126, 1.0, None, torch.Generator().manual_seed(seed), use_cache=False)
    same &= torch.equal(a, b)
print("  the same text with and without the cache, for 3 seeds: %s" % same)
for use in (False, True):
    with dl.Timer(dev) as t:
        G.generate(model, start, 126, 1.0, None, torch.Generator().manual_seed(0), use_cache=use)
    print("  %-14s %.2f s (%.1f ms a character)" % ("with cache" if use else "without cache", t.seconds,
                                                     t.seconds / 126 * 1e3))


@torch.no_grad()
def step_times(use_cache, n=126):
    model.eval()
    seq, caches, feed, out = start.to(dev), None, start.to(dev), []
    for _ in range(n):
        with dl.Timer(dev) as t:
            if use_cache:
                logits, caches = model(feed, caches)
            else:
                logits, _ = model(seq)
        out.append(t.seconds * 1e3)
        nxt = logits[0, -1].argmax().view(1, 1)
        seq = torch.cat([seq, nxt], 1)
        feed = nxt
    return out


fig, ax = plt.subplots(figsize=(6.4, 3.6))
for use, lab in ((False, "without the cache: the whole sequence every step"), (True, "with the cache: one token")):
    st = step_times(use)
    st = [min(st[max(0, i - 2):i + 3]) for i in range(len(st))]       # smooth out the clock's jitter
    ax.plot(range(1, len(st) + 1), st, label=lab)
ax.set_xlabel("length of the sequence so far")
ax.set_ylabel("milliseconds for the next character")
ax.set_title("Writing with a key-value cache (%s)" % ("GPU" if dev.type == "cuda" else "CPU, 4 threads"))
ax.legend(fontsize=8)
print(labplot.save(fig, "lab15_cache"))

# the heads of the first and the last block on one validation list
text_ = val_text.split("\n")[3][:48]
ids = vocab.encode(text_).view(1, -1).to(dev)
seen = {}
hooks = [model.blocks[i].att.register_forward_hook(lambda mod, inp, out, i=i: seen.__setitem__(i, inp[0]))
         for i in (0, 3)]
model.eval()
with torch.no_grad():
    model(ids)
for h in hooks:
    h.remove()
fig, axs = plt.subplots(2, 4, figsize=(12.0, 6.4))
for r, i in enumerate((0, 3)):
    att = model.blocks[i].att
    d = att.qkv.in_features
    q, k, _ = att.qkv(seen[i]).split(d, dim=-1)
    q, k = (z.view(1, -1, att.h, d // att.h).transpose(1, 2) for z in (q, k))
    _, W = attn.attention(q, k, k, attn.causal_mask(q.shape[2], dev))
    for hh in range(4):
        a = axs[r, hh]
        a.imshow(W[0, hh].detach().cpu(), cmap="Blues", vmin=0, vmax=1)
        a.set_xticks(range(len(text_)))
        a.set_xticklabels(list(text_), fontsize=5, family="monospace")
        a.set_yticks(range(len(text_)))
        a.set_yticklabels(list(text_) if hh == 0 else [], fontsize=5, family="monospace")
        a.set_title("block %d, head %d" % (i + 1, hh + 1), fontsize=9)
        a.grid(False)
fig.suptitle("Causal self-attention of the GPT on \"%s\"" % text_, fontsize=10)
print(labplot.save(fig, "lab15_attention"))
os.makedirs("out", exist_ok=True)
torch.save(model.state_dict(), "out/char_gpt.pt")
