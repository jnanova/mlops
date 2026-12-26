"""show_sft.py (Lab 12): foodgpt-base cannot yet answer a question; a LoRA adapter trained here for a few minutes
teaches it the chat format and the tasks; we compare it with the course's foodgpt-chat (every weight fine-tuned on
all the training examples), merge the adapter, and check JSON answers."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import labplot  # noqa: E402
import nlp  # noqa: E402
import sft as T  # noqa: E402

labplot.setup()
dev = nlp.device()
print(nlp.show_device(dev))
train, val = nlp.course("sft_train.jsonl"), nlp.course("sft_val.jsonl")


def kind(ex):
    u = ex["messages"][0]["content"]
    return ("one sheet" if u.startswith("Answer from the product sheet.") else
            "two sheets" if u.startswith("Answer from the product sheets") else
            "food group" if u.startswith("Which food group") else "JSON" if u.startswith("Give the nutrition") else
            "closed book")


print("supervised examples: %d to train, %d to validate; kinds: %s" % (len(train), len(val), ", ".join(
    "%s %d" % (k, sum(kind(e) == k for e in train)) for k in ("one sheet", "two sheets", "food group", "JSON",
                                                             "closed book"))))
ex = next(e for e in val if kind(e) == "one sheet")
print("\nan example:\n%s\n=> %s" % (T.chatml(ex["messages"][:1]), ex["messages"][1]["content"]))

base, tok = nlp.load_gpt("foodgpt-base")
print("\nfoodgpt-base, asked as it is: %r" % T.generate(base.to(dev), tok, ex["messages"][0]["content"], 30, dev))

# 1. LoRA
targets = ("q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj")
total = nlp.count_params(base, trainable_only=False)
nlp.seed(0)                                         # before the adapters: their matrices A are drawn at random
n = T.add_lora(base, targets, r=16, alpha=32)
print("LoRA, r = 16, on all seven projections of the 6 layers: %d trainable parameters, %.1f%% of %d" % (
    n, 100 * n / total, total))
examples = [e for e in (T.sft_example(tok, x["messages"][0]["content"], x["messages"][1]["content"])
                        for x in train) if e]
with nlp.Timer() as t:
    losses = T.train_sft(base, tok, examples, steps=600, batch=8, lr=2e-3, device=dev)
print("600 steps of 8 examples (%.0f%% of an epoch) in %.0f s" % (100 * 4800 / len(examples), t.seconds))
fig, ax = plt.subplots(figsize=(5.6, 3.4))
ax.plot(range(1, len(losses) + 1), losses, lw=0.6, alpha=0.5)
ax.plot(range(25, len(losses) + 1), np.convolve(losses, np.ones(25) / 25, "valid"), lw=2)
ax.set_xlabel("step")
ax.set_ylabel("loss on the answer tokens")
ax.set_title("LoRA fine-tuning of foodgpt-base")
print(labplot.save(fig, "lab12_loss"))

# 2. Accuracy by kind, against foodgpt-chat
chat, _ = nlp.load_gpt("foodgpt-chat")
chat.to(dev)
test = {k: [e for e in val if kind(e) == k][:80] for k in ("one sheet", "two sheets", "food group")}
acc = {"ours (LoRA, 600 steps)": [], "foodgpt-chat (full, 3 epochs)": []}
print("\nexact match on validation examples")
for k, exs in test.items():
    golds = [e["messages"][1]["content"] for e in exs]
    for name, m in (("ours (LoRA, 600 steps)", base), ("foodgpt-chat (full, 3 epochs)", chat)):
        preds = [T.generate(m, tok, e["messages"][0]["content"], 30, dev) for e in exs]
        acc[name].append(T.exact_match(preds, golds))
    print("    %-12s (%d): ours %.3f, foodgpt-chat %.3f" % (k, len(exs), acc["ours (LoRA, 600 steps)"][-1],
                                                           acc["foodgpt-chat (full, 3 epochs)"][-1]))
fig, ax = plt.subplots(figsize=(6.0, 3.6))
x = np.arange(len(test))
for i, (name, v) in enumerate(acc.items()):
    ax.bar(x + (i - 0.5) * 0.38, v, 0.38, label=name)
ax.set_xticks(x)
ax.set_xticklabels(list(test))
ax.set_ylim(0, 1)
ax.set_ylabel("exact match")
ax.set_title("Answers after supervised fine-tuning")
ax.legend(fontsize=8)
print(labplot.save(fig, "lab12_accuracy"))

# 3. JSON answers
js = [e for e in val if kind(e) == "JSON"][:40]
valid = right = 0
for e in js:
    out = T.generate(chat, tok, e["messages"][0]["content"], 60, dev)
    gold = json.loads(e["messages"][1]["content"])
    try:
        got = json.loads(out)
        valid += 1
        right += sum(got.get(k) == v for k, v in gold.items()) / len(gold)
    except (json.JSONDecodeError, AttributeError):
        pass
print("\nfoodgpt-chat asked for JSON 40 times: %d answers parse as JSON; %.3f of the values right on average" % (
    valid, right / len(js)))

# 4. Merging
q = ex["messages"][0]["content"]
before = T.generate(base, tok, q, 30, dev)
for layer in base.model.layers:
    for parent in (layer.self_attn, layer.mlp):
        for name, child in list(parent.named_children()):
            if isinstance(child, T.LoRALinear):
                setattr(parent, name, T.merge(child))
after = T.generate(base, tok, q, 30, dev)
print("\nafter merging the adapters: the same answer: %s (%r)" % (before == after, after))
