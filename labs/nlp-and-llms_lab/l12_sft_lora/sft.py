"""sft.py (Lab 12): teaching a pretrained model to answer: low-rank adapters (LoRA) written out, the chat format, loss
masking, a short supervised fine-tuning run, and greedy generation with a key-value cache.

    LoRALinear(base, r, alpha)        a frozen linear layer plus a trainable low-rank update B A, scaled alpha / r
    merge(layer)                      a plain nn.Linear with the update added into its weight
    add_lora(model, targets, r, alpha) put LoRALinear in place of the named projections; freeze everything else
    chatml(messages, gen)             the text of a conversation in the ChatML format of foodgpt's tokeniser
    sft_example(tok, user, answer)    (ids, labels): labels -100 on the prompt, the answer's ids after it
    collate(examples, pad)            a batch, padded on the right: ids, labels, attention mask
    train_sft(model, tok, examples)   AdamW steps on batches; returns the losses
    generate(model, tok, user, n)     greedy decoding with the cache, stopping at <|im_end|>
    exact_match(preds, golds)         the share of answers that say the same as the gold (sheets.same_answer)
"""
import math
import os
import sys

import torch
from torch import nn

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import sheets  # noqa: E402

IM_END = "<|im_end|>"


class LoRALinear(nn.Module):
    """y = base(x) + (alpha / r) * dropout(x) A^T B^T, with A (r x in) drawn by nn.init.kaiming_uniform_(A,
    a=sqrt(5)) and B (out x r) zero, so that at the start the layer is exactly the base layer. The base layer's
    weight and bias are frozen."""

    def __init__(self, base, r=8, alpha=16, dropout=0.0):
        super().__init__()
        # TODO 12.1: A low-rank adapter
        raise NotImplementedError("TODO 12.1")

    def forward(self, x):
        return self.base(x) + self.scale * (self.drop(x) @ self.A.T @ self.B.T)


def merge(layer):
    """A new nn.Linear (same sizes, bias if the base had one) whose weight is base.weight + scale B A."""
    # TODO 12.2: Merging the adapter
    raise NotImplementedError("TODO 12.2")


def add_lora(model, targets=("q_proj", "v_proj"), r=8, alpha=16, dropout=0.0):
    """Freeze every parameter of model; then replace every nn.Linear whose attribute name is in targets by a
    LoRALinear around it (setattr on its parent module). Returns the number of trainable parameters."""
    # TODO 12.3: Adapters in a model
    raise NotImplementedError("TODO 12.3")


def chatml(messages, gen=True):
    """Each message as "<|im_start|>" + role + "\\n" + content + "<|im_end|>\\n"; then, if gen,
    "<|im_start|>assistant\\n", where the model's answer begins."""
    # TODO 12.4: The chat format
    raise NotImplementedError("TODO 12.4")


def sft_example(tok, user, answer, max_len=512):
    """(ids, labels) for one example: the ids of chatml([user message]) followed by the ids of answer + IM_END
    (each tokenised on its own, add_special_tokens=False); labels are -100 for the prompt's ids and the answer's
    ids for the rest. None if longer than max_len."""
    # TODO 12.5: Masking the prompt
    raise NotImplementedError("TODO 12.5")


def collate(examples, pad):
    """examples: a list of (ids, labels). LongTensors (B, L) of ids padded with pad, labels padded with -100, and
    the attention mask (1 on real tokens), L the longest example."""
    # TODO 12.6: A batch
    raise NotImplementedError("TODO 12.6")


def train_sft(model, tok, examples, steps=300, batch=8, lr=2e-3, seed=0, device="cpu", log=print):
    """steps of AdamW (lr, no weight decay) on the trainable parameters, each on batch examples drawn at random
    (torch.randint with a generator seeded with seed); loss = model(input_ids, attention_mask, labels).loss;
    constant learning rate after 20 warm-up steps; gradient norm clipped to 1. Returns the losses."""
    # TODO 12.7: Supervised fine-tuning
    raise NotImplementedError("TODO 12.7")


@torch.no_grad()
def generate(model, tok, user, max_new=40, device="cpu"):
    """The model's answer to one user message, greedy: run the prompt chatml([user]) once with use_cache=True,
    then feed one token at a time with the cache the last call returned (out.cache; transformers calls it cache
    since version 5.24, past_key_values before), appending the argmax of the last position's scores, until
    the token of IM_END or max_new tokens. Return the decoded new tokens without IM_END, stripped."""
    # TODO 12.8: Greedy generation with a cache
    raise NotImplementedError("TODO 12.8")


def exact_match(preds, golds):
    """The share of preds that say the same as their gold answer (sheets.same_answer)."""
    # TODO 12.9: Exact match
    raise NotImplementedError("TODO 12.9")
