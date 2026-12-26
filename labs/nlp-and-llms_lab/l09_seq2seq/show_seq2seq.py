"""show_seq2seq.py (Lab 9): an encoder-decoder transformer learns English spelling to sound from the CMU
Pronouncing Dictionary: training, greedy against beam search, phoneme and word error rates, BLEU on phonemes, the
words it gets wrong, and where the decoder looks."""
import os
import sys
import zlib

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import torch  # noqa: E402

import labplot  # noqa: E402
import nlp  # noqa: E402
import seq2seq as Q  # noqa: E402

labplot.setup()
dev = nlp.device()
print(nlp.show_device(dev))
d = Q.read_cmudict(nlp.data_path("cmudict.txt.gz"))
part = {w: zlib.crc32(w.encode()) % 10 for w in d}
train = sorted(w for w in d if part[w] >= 2 and len(w) <= 20)
val = sorted(w for w in d if part[w] == 1 and len(w) <= 20)
print("CMU dictionary: %d words; %d to train, %d to validate (the %d with CRC-32 remainder 0 stay for a test)" % (
    len(d), len(train), len(val), sum(1 for w in d if part[w] == 0)))
for w in ("cat", "knight", "phone", "colonel", "rhythm"):
    if w in d:
        print("    %-8s %s" % (w, " ".join(d[w])))
src_v = Q.Vocab({c for w in d for c in w})
tgt_v = Q.Vocab({p for ph in d.values() for p in ph})
print("%d letters, %d phonemes" % (len(src_v.itos) - 3, len(tgt_v.itos) - 3))


def batch(words):
    S = max(len(w) for w in words) + 2
    T = max(len(d[w]) for w in words) + 2
    src = torch.zeros(len(words), S, dtype=torch.long)
    tgt = torch.zeros(len(words), T, dtype=torch.long)
    for i, w in enumerate(words):
        a, b = src_v.encode(w), tgt_v.encode(d[w])
        src[i, :len(a)] = torch.tensor(a)
        tgt[i, :len(b)] = torch.tensor(b)
    return src.to(dev), tgt.to(dev)


def greedy_all(model, words):
    hyps = []
    for s in range(0, len(words), 256):
        src, _ = batch(words[s:s + 256])
        hyps += [tgt_v.decode(row.tolist()[1:]) for row in Q.greedy(model, src, 30)]
    return hyps


nlp.seed(0)
model = Q.G2P(len(src_v.itos), len(tgt_v.itos), d=128, layers=2).to(dev)
print("the model: %d parameters" % nlp.count_params(model))
opt = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=0.01)
EPOCHS, B = 8, 128
steps = EPOCHS * ((len(train) + B - 1) // B)
sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=1e-3, total_steps=steps, pct_start=0.1)
lossf = torch.nn.CrossEntropyLoss(ignore_index=Q.PAD, label_smoothing=0.1)
check = val[::10]
refs = [d[w] for w in check]
curve = []
rng = np.random.default_rng(0)
with nlp.Timer() as t:
    for ep in range(1, EPOCHS + 1):
        order = sorted(rng.permutation(len(train)).tolist(), key=lambda i: len(train[i]))   # similar lengths
        groups = [order[i:i + B] for i in range(0, len(order), B)]
        rng.shuffle(groups)
        model.train()
        tot = 0.0
        for g in groups:
            src, tgt = batch([train[i] for i in g])
            loss = lossf(model(src, tgt[:, :-1]).reshape(-1, len(tgt_v.itos)), tgt[:, 1:].reshape(-1))
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
            sched.step()
            tot += loss.item()
        model.eval()
        per, wer = Q.error_rates(refs, greedy_all(model, check))
        curve.append((ep, tot / len(groups), per, wer))
        print("epoch %d: training loss %.3f; on %d validation words PER %.3f, WER %.3f" % (ep, tot / len(groups),
                                                                                         len(check), per, wer))
print("trained in %.0f s" % t.seconds)

fig, ax = plt.subplots(figsize=(5.8, 3.6))
ax.plot([c[0] for c in curve], [c[2] for c in curve], marker="o", label="phoneme error rate")
ax.plot([c[0] for c in curve], [c[3] for c in curve], marker="s", label="word error rate")
ax.set_xlabel("epoch")
ax.set_ylabel("error rate (validation, greedy)")
ax.set_ylim(0, None)
ax.set_title("Spelling to sound: errors fall epoch by epoch")
ax.legend()
print(labplot.save(fig, "lab09_curve"))

# Greedy against beam search, on 600 validation words
words = val[::20][:600]
refs = [d[w] for w in words]
with nlp.Timer() as t1:
    g = greedy_all(model, words)
results = {"greedy": (g, t1.seconds)}
for k in (2, 4):
    with nlp.Timer() as t2:
        bm = [tgt_v.decode(Q.beam_search(model, batch([w])[0], k=k, max_len=30, alpha=1.0)[1:]) for w in words]
    results["beam %d" % k] = (bm, t2.seconds)
print("\n%-8s %8s %8s %12s %10s" % ("", "PER", "WER", "BLEU-4", "seconds"))
for name, (h, sec) in results.items():
    per, wer = Q.error_rates(refs, h)
    print("%-8s %8.3f %8.3f %12.1f %10.1f" % (name, per, wer, Q.bleu(refs, h), sec))
try:
    import sacrebleu
    sb = sacrebleu.corpus_bleu([" ".join(h) for h in results["greedy"][0]], [[" ".join(r) for r in refs]],
                               tokenize="none", force=True)
    print("sacreBLEU of the greedy outputs: %.1f (ours: %.1f)" % (sb.score, Q.bleu(refs, results["greedy"][0])))
except ImportError:
    print("sacreBLEU is not installed: 'pip install sacrebleu' to compare it with ours")
print("\nsome words the model gets wrong (greedy):")
shown = 0
for w, r, h in zip(words, refs, g):
    if r != h and shown < 8:
        print("    %-14s true %-22s got %s" % (w, " ".join(r), " ".join(h)))
        shown += 1
for w in ("puttaparthi", "biryani", "chatbot", "tokeniser"):
    s = torch.tensor([src_v.encode(w)], device=dev)
    out = tgt_v.decode(Q.greedy(model, s, 30)[0, 1:].tolist())
    print("    %-14s (not in the dictionary) -> %s" % (w, " ".join(out)))

# Where the decoder looks: cross-attention of the last layer, averaged over its heads
w = "knight"
src = torch.tensor([src_v.encode(w)], device=dev)
out = Q.greedy(model, src, 30)[0].tolist()
end = out.index(Q.EOS) if Q.EOS in out else len(out)
tgt = torch.tensor([out[:end]], device=dev)
with torch.no_grad():
    mem = model.encode(src)
    x = model.embed(model.tgt_emb, tgt)
    causal = torch.ones(tgt.shape[1], tgt.shape[1], dtype=torch.bool, device=dev).triu(1)
    layers = model.tf.decoder.layers
    for layer in layers[:-1]:
        x = layer(x, mem, tgt_mask=causal)
    last = layers[-1]
    x = last.norm1(x + last.self_attn(x, x, x, attn_mask=causal, need_weights=False)[0])
    _, A = last.multihead_attn(x, mem, mem, need_weights=True, average_attn_weights=True)
A = A[0].cpu().numpy()
fig, ax = plt.subplots(figsize=(4.8, 3.6))
ax.imshow(A, cmap="Greys", aspect="auto")
ax.set_xticks(range(src.shape[1]))
ax.set_xticklabels(["<s>"] + list(w) + ["</s>"])
ax.set_yticks(range(tgt.shape[1]))
ax.set_yticklabels(["(start)"] + tgt_v.decode(out[1:end]))
ax.set_xlabel("letters (encoder)")
ax.set_ylabel("producing the phoneme after")
ax.grid(False)
ax.set_title("Where the decoder looks for 'knight'")
print(labplot.save(fig, "lab09_attention"))
