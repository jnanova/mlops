"""E8. One small language model asked in 30 ways: 6 wordings, 5 orders of the options.

The model (FLAN-T5 base, about 250 million weights) gets the name of a product and the
seven food groups; its answer is the group to which it gives the highest probability.
300 open names, no training. Writes results/e8_prompts.csv, one column for each prompt.

This program is the only one that needs PyTorch and transformers, about 1 GB for the
model, and 20 to 40 minutes on a processor. The results are in this folder:

    python3 experiments/e8_prompts.py [FOLDER OR NAME OF THE MODEL]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from rmlab import RESULTS, names

MODEL, SEED, NAMES, BATCH = "google/flan-t5-base", 702, 300, 30
WORDINGS = [
    'Which food group does the product "{x}" belong to?\n\nOptions: {o}\n\nAnswer:',
    "Classify the product name into one food group.\n\nProduct: {x}\n\n"
    "Food groups: {o}\n\nFood group:",
    "{x}\n\nWhat kind of food is this? Choose from: {o}.",
    "Product name: {x}\nChoose the best category: {o}\nCategory:",
    'A shop sells "{x}". On which shelf should it go? The shelves are: {o}.',
    "Question: what is the food group of {x}?\nPossible answers: {o}\nAnswer:"]


def orders(k, n=5):
    """The k options in alphabetical order, then in n - 1 random orders."""
    shuffled = [np.random.default_rng(s).permutation(k) for s in range(1, n)]
    return [np.arange(k)] + shuffled


def answers(prompts, options, model, tok):
    """For each prompt, the number of the option with the highest probability."""
    import torch
    x = tok(prompts, return_tensors="pt", padding=True)
    y = tok(options, return_tensors="pt", padding=True)
    labels = y.input_ids.masked_fill(y.attention_mask == 0, -100)
    p, k = len(prompts), len(options)
    with torch.inference_mode():
        out = model(input_ids=x.input_ids.repeat_interleave(k, 0),
                    attention_mask=x.attention_mask.repeat_interleave(k, 0),
                    labels=labels.repeat(p, 1))
    log_p = out.logits.log_softmax(-1)
    want = labels.repeat(p, 1).clamp(min=0)[..., None]
    score = (log_p.gather(-1, want)[..., 0] * y.attention_mask.repeat(p, 1)).sum(-1)
    return score.reshape(p, k).argmax(1).numpy()


def main(where=MODEL):
    from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
    tok = AutoTokenizer.from_pretrained(where)
    model = AutoModelForSeq2SeqLM.from_pretrained(where).eval()
    data = names.load()
    data = data.iloc[np.random.default_rng(SEED).permutation(len(data))[:NAMES]]
    groups = sorted(data.group.unique())
    options = [g.lower() for g in groups]
    out = pd.DataFrame({"name": data.name, "group": data.group})
    for w, wording in enumerate(WORDINGS, 1):
        for o, order in enumerate(orders(len(options)), 1):
            text = ", ".join(options[i] for i in order)
            ask = [wording.format(x=n, o=text) for n in data.name]
            a = np.concatenate([answers(ask[i:i + BATCH], options, model, tok)
                                for i in range(0, NAMES, BATCH)])
            out[f"w{w}o{o}"] = [groups[i] for i in a]
            right = (out[f"w{w}o{o}"] == out.group).mean()
            print(f"wording {w}, order {o}: {right:.3f}")
    out.to_csv(RESULTS / "e8_prompts.csv", index=False)


if __name__ == "__main__":
    main(*sys.argv[1:])
