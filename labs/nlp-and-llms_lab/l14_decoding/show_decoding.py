"""show_decoding.py (Lab 14): one next-token distribution under three temperatures; what temperature, top-p and
min-p do to the variety and the repetition of foodgpt-base's text; foodgpt-chat's food groups by scoring the nine
labels, with a reliability diagram; free against constrained answers; and examples in the prompt of the base
model."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import torch  # noqa: E402

import decoding as C  # noqa: E402
import labplot  # noqa: E402
import nlp  # noqa: E402
import sft_given  # noqa: E402

labplot.setup()
dev = nlp.device()
print(nlp.show_device(dev))
base, tok = nlp.load_gpt("foodgpt-base")
chat, _ = nlp.load_gpt("foodgpt-chat")
base.to(dev)
chat.to(dev)
G = nlp.GROUPS

# 1. One distribution, three temperatures
prompt = "Product: Masala"
with torch.no_grad():
    s = base(**tok(prompt, return_tensors="pt").to(dev)).logits[0, -1].float().cpu()
top = torch.topk(s, 10).indices
fig, axs = plt.subplots(1, 3, figsize=(10.0, 3.2), sharey=True)
for ax, t in zip(axs, (0.5, 1.0, 2.0)):
    pr = torch.softmax(C.temperature(s, t), -1)
    ax.bar(range(10), pr[top].numpy())
    ax.set_xticks(range(10))
    ax.set_xticklabels([repr(tok.decode([int(i)]))[1:-1] for i in top], rotation=60, fontsize=7)
    ax.set_title("temperature %.1f: top 10 hold %.0f%%" % (t, 100 * pr[top].sum()), fontsize=9)
axs[0].set_ylabel("probability of the next token")
fig.suptitle("After %r: the same scores, three temperatures" % prompt, fontweight="bold")
print(labplot.save(fig, "lab14_temperature"))


# 2. Variety and repetition
def distinct2(texts):
    grams = [tuple(t[i:i + 2]) for t in texts for i in range(len(t) - 1)]
    return len(set(grams)) / max(1, len(grams))


def repeats(t):
    tri = [tuple(t[i:i + 3]) for i in range(len(t) - 2)]
    return 1 - len(set(tri)) / max(1, len(tri))


prompts = ["Product: %s" % n for n in ("Masala", "Chocolate", "Instant", "Organic", "Tomato")]
settings = {"greedy": dict(k=1), "t 0.7": dict(t=0.7), "t 1.0": dict(t=1.0), "t 1.3": dict(t=1.3),
            "t 1.0, top-p 0.9": dict(p=0.9), "t 1.0, min-p 0.1": dict(m=0.1),
            "t 1.0, repetition 1.3": dict(r=1.3)}
print("\n%-24s %12s %18s" % ("60 new tokens, 20 runs", "distinct-2", "repeated trigrams"))
rows = []
for name, kw in settings.items():
    g = torch.Generator().manual_seed(0)
    outs = [C.sample(base, tok, p_, 60, gen=g, **kw) for p_ in prompts for _ in range(4)]
    rows.append((name, distinct2(outs), np.mean([repeats(o) for o in outs])))
    print("%-24s %12.3f %18.3f" % rows[-1])
    if name in ("greedy", "t 1.0", "t 1.3"):
        print("    e.g. %r" % tok.decode(outs[0])[:150])

# 3. Scoring the labels: foodgpt-chat on the classification prompt
val = [e for e in nlp.course("sft_val.jsonl") if e["messages"][0]["content"].startswith("Which food group")][:150]
conf, right, preds = [], [], []
for e in val:
    q = sft_given.chatml(e["messages"][:1])
    lp = C.label_logprobs(chat, tok, q, G, suffix="<|im_end|>")
    pr = torch.softmax(lp, 0)
    k = int(pr.argmax())
    conf.append(float(pr[k]))
    right.append(G[k] == e["messages"][1]["content"])
    preds.append(G[k])
print("\nfoodgpt-chat, by scoring the nine labels, on %d validation products: accuracy %.3f, mean confidence %.3f, "
      "ECE %.3f" % (len(val), np.mean(right), np.mean(conf), C.ece(conf, right)))
bins = np.linspace(0, 1, 11)
idx = np.clip(np.digitize(conf, bins) - 1, 0, 9)
fig, ax = plt.subplots(figsize=(4.6, 4.2))
xs, ys, ns = [], [], []
for b in range(10):
    sel = idx == b
    if sel.any():
        xs.append(np.mean(np.array(conf)[sel]))
        ys.append(np.mean(np.array(right)[sel]))
        ns.append(sel.sum())
ax.plot([0, 1], [0, 1], "--", color="grey", lw=1, label="perfect calibration")
ax.scatter(xs, ys, s=[10 + 3 * n for n in ns], label="bins (area: items)")
ax.set_xlabel("confidence")
ax.set_ylabel("accuracy")
ax.set_xlim(0, 1.02)
ax.set_ylim(0, 1.02)
ax.set_title("Reliability of foodgpt-chat's groups")
ax.legend(fontsize=8, loc="upper left")
print(labplot.save(fig, "lab14_reliability"))

# 4. Free against constrained answers
stop = tok.convert_tokens_to_ids("<|im_end|>")
trie = C.Trie([tok(g, add_special_tokens=False)["input_ids"] for g in G])
free_ok = cons_ok = free_valid = 0
for e in val[:80]:
    u = e["messages"][0]["content"]
    gold = e["messages"][1]["content"]
    f = sft_given.generate(chat, tok, u, 12, dev)
    c = tok.decode(C.constrained_greedy(chat, tok, sft_given.chatml(e["messages"][:1]), trie, stop))
    free_valid += f in G
    free_ok += f == gold
    cons_ok += c == gold
print("\n80 products: free greedy answers that are one of the nine groups %d, right %d; constrained to the nine "
      "groups: right %d" % (free_valid, free_ok, cons_ok))

# 5. Examples in the prompt of the base model
food = nlp.food()
food = food[food["food_group"].isin(G)]
tr = nlp.food_split(food, "train").sample(frac=1, random_state=0)
vb = nlp.food_split(food, "val_b").sample(120, random_state=0)
shots_pool = [(r.product_name, r.food_group) for r in tr.itertuples()]
res = []
for k in (0, 1, 3, 6, 9):
    ok = 0
    for i, r in enumerate(vb.itertuples()):
        ex = shots_pool[i * 9:i * 9 + k]
        lp = C.label_logprobs(base, tok, C.few_shot(ex, r.product_name), [" " + g for g in G], suffix="\n")
        ok += G[int(lp.argmax())] == r.food_group
    res.append((k, ok / len(vb)))
    print("foodgpt-base with %d examples in the prompt: accuracy %.3f on %d products (names only)" % (k, res[-1][1],
                                                                                                len(vb)))
fig, ax = plt.subplots(figsize=(5.0, 3.4))
ax.plot([r[0] for r in res], [r[1] for r in res], marker="o")
ax.axhline(1 / 9, ls="--", color="grey", lw=1)
ax.text(9, 1 / 9, "chance", ha="right", va="bottom", fontsize=8)
ax.set_xlabel("solved examples in the prompt")
ax.set_ylabel("accuracy")
ax.set_ylim(0, 1)
ax.set_title("In-context learning in a 6-million-parameter model")
print(labplot.save(fig, "lab14_icl"))
