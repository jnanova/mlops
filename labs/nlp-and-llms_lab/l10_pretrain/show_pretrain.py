"""show_pretrain.py (Lab 10): a tokeniser trained in a second; packing; the course's foodgpt-base counted, costed and
compared; a scaling law from six small models trained here; the training curve and perplexity of foodgpt-base on
product text and on books; and what it writes."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import torch  # noqa: E402
from transformers import LlamaForCausalLM  # noqa: E402

import labplot  # noqa: E402
import nlp  # noqa: E402
import pretrain as P  # noqa: E402

labplot.setup()
dev = nlp.device()
print(nlp.show_device(dev))
rows = nlp.course("pretrain_train.jsonl")
val_rows = nlp.course("pretrain_val.jsonl")
products = [r["text"] for r in rows if r["source"] == "products"]
print("pretraining texts: %d (%d about products, %d passages of books)" % (len(rows), len(products),
                                                                          len(rows) - len(products)))
print("a product text: %s" % products[0][:240])

# 1. A tokeniser of our own
with nlp.Timer() as t:
    tok2k = P.train_tokenizer(products, V=2000)
print("\na byte-level BPE of 2,000 entries trained on the product texts in %.1f s" % t.seconds)
food_tok = nlp.tokenizer("foodgpt")
vp = "\n".join(r["text"] for r in val_rows if r["source"] == "products")
vb = "\n".join(r["text"] for r in val_rows if r["source"] == "books")
for name, tk in (("ours, 2,000", tok2k), ("foodgpt, 8,000", food_tok), ("GPT-2, 50,257", nlp.tokenizer("gpt2"))):
    print("    %-16s bytes per token: products %.2f, books %.2f" % (name, len(vp.encode()) / len(tk.encode(vp).ids),
                                                                   len(vb.encode()) / len(tk.encode(vb).ids)))

# 2. Packing
docs = [tok2k.encode(x).ids for x in products]
blocks = P.pack(docs, 128, 0)
val_blocks = P.pack([tok2k.encode(r["text"]).ids for r in val_rows if r["source"] == "products"], 128, 0)
print("\npacked: %d training blocks and %d validation blocks of 128 tokens; a block mixes %.1f products on average"
      % (len(blocks), len(val_blocks), float((blocks == 0).sum(1).float().mean()) + 1))

# 3. foodgpt-base counted and costed
base, tok = nlp.load_gpt("foodgpt-base")
c = base.config
recipe = json.load(open(os.path.join(nlp.model_path("foodgpt-base"), "RECIPE.json")))
N = P.llama_params(c)
D = recipe["tokens_seen"]
print("\nfoodgpt-base: %d layers, d = %d, %d heads (%d for keys and values), vocabulary %d" % (
    c.num_hidden_layers, c.hidden_size, c.num_attention_heads, c.num_key_value_heads, c.vocab_size))
print("    parameters by the formula %d, by PyTorch %d; the embedding is %.0f%% of them" % (
    N, nlp.count_params(base), 100 * c.vocab_size * c.hidden_size / N))
print("    trained on %.1f million tokens: 6 N D = %.2e operations; Chinchilla's 20 tokens per parameter would be %.0f "
      "million tokens" % (D / 1e6, P.train_flops(N, D), 20 * N / 1e6))
print("    for scale: 8 billion parameters on 15 trillion tokens = %.1e operations, %.0e times as many" % (
    P.train_flops(8e9, 15e12), P.train_flops(8e9, 15e12) / P.train_flops(N, D)))

# 4. A scaling law in miniature
sizes = [(32, 2), (48, 2), (64, 2), (96, 2), (128, 2), (192, 2)]
pts = []
print("\nsix small models, each trained for 400 steps of 16 blocks (%.2f million tokens)" % (
    400 * 16 * 128 / 1e6))
print("%6s %7s %16s %12s %8s" % ("d", "layers", "non-embedding N", "val loss", "seconds"))
for d, L in sizes:
    nlp.seed(0)
    m = LlamaForCausalLM(P.tiny_gpt(d, L, tok2k.get_vocab_size())).to(dev)
    n_ne = P.llama_params(m.config) - m.config.vocab_size * d
    with nlp.Timer() as t:
        P.train_lm(m, blocks, steps=400, batch=16, lr=3e-3, device=dev)
    vl = float(np.log(P.perplexity(m, val_blocks, device=dev)))
    pts.append((n_ne, vl))
    print("%6d %7d %16d %12.4f %8.1f" % (d, L, n_ne, vl, t.seconds))
Ns, Ls = np.array([p[0] for p in pts]), np.array([p[1] for p in pts])
a, alpha, E = P.fit_power_law(Ns, Ls)
print("fit: L(N) = %.2f N^-%.3f + %.3f" % (a, alpha, E))
fig, ax = plt.subplots(figsize=(5.8, 3.8))
ax.plot(Ns, Ls, "o", label="trained here")
grid = np.geomspace(Ns.min() / 2, Ns.max() * 8, 100)
ax.plot(grid, a * grid ** -alpha + E, "--", label="a N^-%.2f + %.2f" % (alpha, E))
ax.axhline(E, color="grey", lw=0.8)
ax.set_xscale("log")
ax.set_xlabel("non-embedding parameters N")
ax.set_ylabel("validation loss (nats per token)")
ax.set_title("Bigger models, lower loss, by a power law")
ax.legend()
print(labplot.save(fig, "lab10_scaling"))

# 5. foodgpt-base: its training curve, and perplexity on two kinds of text
log = [json.loads(x) for x in open(os.path.join(nlp.model_path("foodgpt-base"), "train_log.jsonl"))]
fig, ax = plt.subplots(figsize=(6.0, 3.8))
ax.plot([r["tokens"] / 1e6 for r in log], [r["train_loss"] for r in log], label="training batches (mixed)")
for key, name in (("val_products", "validation: products"), ("val_books", "validation: books")):
    pts_ = [(r["tokens"] / 1e6, r[key]) for r in log if key in r]
    ax.plot([p[0] for p in pts_], [p[1] for p in pts_], marker="o", label=name)
ax.set_xlabel("tokens seen (millions)")
ax.set_ylabel("loss (nats per token)")
ax.set_title("foodgpt-base: pretraining")
ax.legend()
print(labplot.save(fig, "lab10_curve"))
for name in ("products", "books"):           # as in its training log: texts joined by eos, blocks of 512, at most 48
    ids = []
    for r in val_rows:
        if r["source"] == name:
            ids += food_tok.encode(r["text"]).ids + [0]
    nb = min(48, len(ids) // 512)
    bl = torch.tensor(ids[:nb * 512]).view(nb, 512)
    ppl = P.perplexity(base.to(dev), bl, device=dev)
    print("foodgpt-base on validation %s (%d blocks of 512 tokens): loss %.3f, perplexity %.2f" % (
        name, nb, float(np.log(ppl)), ppl))

# 6. What it writes (greedy)
for prompt in ("Amul Masti Dahi is a", "Product: Parle-G Biscuits\nBrand:", "It was a dark and stormy night"):
    ids = tok(prompt, return_tensors="pt").to(dev)
    out = base.generate(**ids, max_new_tokens=40, do_sample=False, pad_token_id=0)
    print("\n%r\n  -> %r" % (prompt, tok.decode(out[0, ids["input_ids"].shape[1]:])))
