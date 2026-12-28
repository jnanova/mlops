"""sft_given.py: given. The solution of l12_sft_lora/sft.py (Lab 12), for the sessions that come after it.
Do not edit: tools/make_common.py writes this file from the lab's solution."""

# sft.py (Lab 12): teaching a pretrained model to answer: low-rank adapters (LoRA) written out, the chat format, loss
# masking, a short supervised fine-tuning run, and greedy generation with a key-value cache.
#
#     LoRALinear(base, r, alpha)        a frozen linear layer plus a trainable low-rank update B A, scaled alpha / r
#     merge(layer)                      a plain nn.Linear with the update added into its weight
#     add_lora(model, targets, r, alpha) put LoRALinear in place of the named projections; freeze everything else
#     chatml(messages, gen)             the text of a conversation in the ChatML format of foodgpt's tokeniser
#     sft_example(tok, user, answer)    (ids, labels): labels -100 on the prompt, the answer's ids after it
#     collate(examples, pad)            a batch, padded on the right: ids, labels, attention mask
#     train_sft(model, tok, examples)   AdamW steps on batches; returns the losses
#     generate(model, tok, user, n)     greedy decoding with the cache, stopping at <|im_end|>
#     exact_match(preds, golds)         the share of answers that say the same as the gold (sheets.same_answer)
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
        self.base, self.r, self.scale = base, r, alpha / r
        for p in base.parameters():
            p.requires_grad = False
        self.A = nn.Parameter(torch.empty(r, base.in_features))
        self.B = nn.Parameter(torch.zeros(base.out_features, r))
        nn.init.kaiming_uniform_(self.A, a=math.sqrt(5))
        self.drop = nn.Dropout(dropout)

    def forward(self, x):
        return self.base(x) + self.scale * (self.drop(x) @ self.A.T @ self.B.T)


def merge(layer):
    """A new nn.Linear (same sizes, bias if the base had one) whose weight is base.weight + scale B A."""
    b = layer.base
    out = nn.Linear(b.in_features, b.out_features, bias=b.bias is not None)
    with torch.no_grad():
        out.weight.copy_(b.weight + layer.scale * layer.B @ layer.A)
        if b.bias is not None:
            out.bias.copy_(b.bias)
    return out


def add_lora(model, targets=("q_proj", "v_proj"), r=8, alpha=16, dropout=0.0):
    """Freeze every parameter of model; then replace every nn.Linear whose attribute name is in targets by a
    LoRALinear around it (setattr on its parent module). Returns the number of trainable parameters."""
    for p in model.parameters():
        p.requires_grad = False
    for parent in list(model.modules()):
        for name, child in list(parent.named_children()):
            if name in targets and isinstance(child, nn.Linear):
                setattr(parent, name, LoRALinear(child, r, alpha, dropout))
    return sum(p.numel() for p in model.parameters() if p.requires_grad)


def chatml(messages, gen=True):
    """Each message as "<|im_start|>" + role + "\\n" + content + "<|im_end|>\\n"; then, if gen,
    "<|im_start|>assistant\\n", where the model's answer begins."""
    s = "".join("<|im_start|>%s\n%s%s\n" % (m["role"], m["content"], IM_END) for m in messages)
    return s + ("<|im_start|>assistant\n" if gen else "")


def sft_example(tok, user, answer, max_len=512):
    """(ids, labels) for one example: the ids of chatml([user message]) followed by the ids of answer + IM_END
    (each tokenised on its own, add_special_tokens=False); labels are -100 for the prompt's ids and the answer's
    ids for the rest. None if longer than max_len."""
    p = tok(chatml([{"role": "user", "content": user}]), add_special_tokens=False)["input_ids"]
    a = tok(answer + IM_END, add_special_tokens=False)["input_ids"]
    if len(p) + len(a) > max_len:
        return None
    return p + a, [-100] * len(p) + a


def collate(examples, pad):
    """examples: a list of (ids, labels). LongTensors (B, L) of ids padded with pad, labels padded with -100, and
    the attention mask (1 on real tokens), L the longest example."""
    L = max(len(e[0]) for e in examples)
    ids = torch.full((len(examples), L), pad, dtype=torch.long)
    lab = torch.full((len(examples), L), -100, dtype=torch.long)
    att = torch.zeros((len(examples), L), dtype=torch.long)
    for i, (x, y) in enumerate(examples):
        ids[i, :len(x)] = torch.tensor(x)
        lab[i, :len(y)] = torch.tensor(y)
        att[i, :len(x)] = 1
    return ids, lab, att


def train_sft(model, tok, examples, steps=300, batch=8, lr=2e-3, seed=0, device="cpu", log=print):
    """steps of AdamW (lr, no weight decay) on the trainable parameters, each on batch examples drawn at random
    (torch.randint with a generator seeded with seed); loss = model(input_ids, attention_mask, labels).loss;
    constant learning rate after 20 warm-up steps; gradient norm clipped to 1. Returns the losses."""
    g = torch.Generator().manual_seed(seed)
    params = [p for p in model.parameters() if p.requires_grad]
    opt = torch.optim.AdamW(params, lr=lr, weight_decay=0.0)
    model.train()
    losses = []
    for s in range(steps):
        for gr in opt.param_groups:
            gr["lr"] = lr * min(1.0, (s + 1) / 20)
        idx = torch.randint(0, len(examples), (batch,), generator=g).tolist()
        ids, lab, att = (t.to(device) for t in collate([examples[i] for i in idx], tok.pad_token_id))
        loss = model(input_ids=ids, attention_mask=att, labels=lab).loss
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(params, 1.0)
        opt.step()
        losses.append(loss.item())
        if log and (s + 1) % 50 == 0:
            log("step %d: mean loss of the last 50 steps %.3f" % (s + 1, sum(losses[-50:]) / 50))
    model.eval()
    return losses


@torch.no_grad()
def generate(model, tok, user, max_new=40, device="cpu"):
    """The model's answer to one user message, greedy: run the prompt chatml([user]) once with use_cache=True,
    then feed one token at a time with the cache the last call returned (out.cache; transformers calls it cache
    since version 5.24, past_key_values before), appending the argmax of the last position's scores, until
    the token of IM_END or max_new tokens. Return the decoded new tokens without IM_END, stripped."""
    ids = tok(chatml([{"role": "user", "content": user}]), add_special_tokens=False,
              return_tensors="pt")["input_ids"].to(device)
    stop = tok.convert_tokens_to_ids(IM_END)
    out = model(input_ids=ids, use_cache=True)
    cache, new = out.cache, []
    for _ in range(max_new):
        nxt = int(out.logits[0, -1].argmax())
        if nxt == stop:
            break
        new.append(nxt)
        out = model(input_ids=torch.tensor([[nxt]], device=device), cache=cache, use_cache=True)
        cache = out.cache
    return tok.decode(new).strip()


def exact_match(preds, golds):
    """The share of preds that say the same as their gold answer (sheets.same_answer)."""
    return sum(sheets.same_answer(p, g) for p, g in zip(preds, golds)) / len(golds)
