"""show_charlm.py (Lab 12): counting models against a GRU language model of ingredient lists, in bits per
character on the validation lists; what temperature does to the next-character distribution; and new lists
written by the model."""
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402

import charlm as C  # noqa: E402
import dl  # noqa: E402
import labplot  # noqa: E402
import optimsched  # noqa: E402

labplot.setup()
dev = dl.device()
print(dl.show_device(dev))
train_text, val_text = C.stream("train"), C.stream("val")
vocab = C.CharVocab(train_text)
tr, va = vocab.encode(train_text), vocab.encode(val_text)
print("training lists: %d characters; validation lists: %d characters; %d different characters" % (
    len(tr), len(va), len(vocab)))
print("\nbits per character on the validation lists")
print("  uniform over %d characters   %.3f" % (len(vocab), torch.log2(torch.tensor(float(len(vocab)))).item()))
b1 = C.ngram_bits(train_text, val_text, 1, len(vocab))
b2 = C.ngram_bits(train_text, val_text, 2, len(vocab))
print("  unigram (add-one)             %.3f" % b1)
print("  bigram (add-one)              %.3f" % b2)

STEPS, B, T, LR = int(os.environ.get("STEPS", 1500)), 64, 128, 3e-3
dl.seed(0)
model = C.CharGRU(len(vocab), 64, 256).to(dev)
opt = torch.optim.AdamW(model.parameters(), lr=LR, weight_decay=0.01)
sch = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: optimsched.warmup_cosine(s, 100, STEPS))
gen = torch.Generator().manual_seed(0)
val_probe = va[:20000]
log, run_loss = [], None
print("\nthe GRU: %d parameters; %d steps of %d windows of %d characters, AdamW lr %g, warm-up and cosine"
      % (dl.count_params(model), STEPS, B, T, LR))
t0 = time.perf_counter()
for step in range(1, STEPS + 1):
    model.train()
    x, y = C.batches(tr, B, T, gen)
    x, y = x.to(dev), y.to(dev)
    logits, _ = model(x)                      # teacher forcing: the true previous characters go in
    loss = F.cross_entropy(logits.reshape(-1, len(vocab)), y.reshape(-1))
    opt.zero_grad(set_to_none=True)
    loss.backward()
    torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
    opt.step()
    sch.step()
    run_loss = loss.item() if run_loss is None else 0.95 * run_loss + 0.05 * loss.item()
    if step % 100 == 0 or step == 1:
        vb = C.bits_per_char(model, val_probe, 256, dev)
        log.append((step, run_loss / 0.6931471805599453, vb))
        print("  step %5d  train %.3f bits/char  validation (first 20,000 characters) %.3f  (%.0f s)" % (
            step, log[-1][1], vb, time.perf_counter() - t0))
secs = time.perf_counter() - t0
full = C.bits_per_char(model, va, 256, dev)
print("the GRU on all %d validation characters: %.3f bits per character (training took %.0f s)" % (len(va), full, secs))

fig, ax = plt.subplots(figsize=(6.4, 3.8))
ax.plot([s for s, _, _ in log], [t for _, t, _ in log], marker="o", ms=3, label="GRU, training windows")
ax.plot([s for s, _, _ in log], [v for _, _, v in log], marker="s", ms=3, label="GRU, validation")
ax.axhline(b1, color="grey", ls="--", lw=1)
ax.text(STEPS * 0.62, b1 + 0.05, "unigram %.2f" % b1, fontsize=8, color="grey")
ax.axhline(b2, color="grey", ls=":", lw=1)
ax.text(STEPS * 0.62, b2 + 0.05, "bigram %.2f" % b2, fontsize=8, color="grey")
ax.set_ylim(1.0, max(b1 + 0.4, 4.6))
ax.set_xlabel("training step")
ax.set_ylabel("bits per character")
ax.set_title("A character language model of ingredient lists")
ax.legend(fontsize=8)
print(labplot.save(fig, "lab12_bits"))

# what temperature does: the next character after a prompt
prompt = "sugar, wheat fl"
model.eval()
with torch.no_grad():
    logits, _ = model(vocab.encode(prompt).unsqueeze(0).to(dev))
z = logits[0, -1].float().cpu()
top = torch.topk(z, 8).indices
fig, axs = plt.subplots(1, 3, figsize=(10.0, 3.0), sharey=True)
for a, temp in zip(axs, (0.5, 1.0, 2.0)):
    p = torch.softmax(z / temp, -1)
    a.bar([repr(vocab.itos[i])[1:-1] for i in top], p[top].numpy(), color=labplot.PALETTE[0])
    a.set_title("temperature %.1f" % temp, fontsize=9)
    a.set_xlabel("next character")
axs[0].set_ylabel("probability")
fig.suptitle("After \"%s\": the eight likeliest next characters" % prompt, fontsize=10)
print(labplot.save(fig, "lab12_temperature"))

print("\nnew lists, each after the prompt \"\\n\" (the start of a list), 160 characters:")
for temp, k in ((0.5, None), (1.0, None), (1.0, 5), (1.5, None)):
    s = C.sample(model, vocab, "\n", 160, temp, k, torch.Generator().manual_seed(1), dev)
    first = s[1:].split("\n")[0]
    print("  temperature %.1f%s: %s" % (temp, ", top-%d" % k if k else "", first[:150]))

os.makedirs("out", exist_ok=True)
torch.save(model.state_dict(), "out/char_gru.pt")
with open("out/charlm_result.json", "w") as f:
    json.dump({"unigram": b1, "bigram": b2, "gru_val_bits": full, "gru_params": dl.count_params(model),
               "steps": STEPS, "batch": B, "window": T, "seconds": secs}, f, indent=1)
print("saved out/char_gru.pt and out/charlm_result.json (Lab 15 compares its GPT with them)")
