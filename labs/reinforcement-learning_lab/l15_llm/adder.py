"""adder.py (Lab 15, given): the course's small language model, a transformer that adds two numbers below 100.

A sum is written as text: the prompt "07+45=" (each number with two digits, so that every prompt has six tokens),
then the answer and an end mark, "52$". The model reads a sequence of tokens and gives, at each position, scores
(logits) for the next token, exactly as a large language model does; it is only much smaller (2 layers, 4 heads,
width 64, about 100,000 parameters).

    VOCAB, PAD, NTOK, T, L   the tokens 0-9 + = $, the padding token, the number of real tokens, the prompt length (6)
                             and the longest sequence (10: "99+99=198$")
    encode(text), decode(row)                         text to token ids and back
    Adder()                                           the network: model(x) gives logits of shape (batch, length, 14)
    split()                                           the 10,000 problems (a, b), a, b in 0-99, cut once (seed 603)
                                                      into 8,000 for training and 2,000 for testing
    pretraining_text(pairs, slip=0.6, seed=603)       the text the model was pretrained on: the sums, but on a
                                                      problem with a carry the answer forgets the carry with
                                                      probability slip ("57+38=85$"): the model learns the habit
    prompts(pairs)                                    the prompts as a tensor (len(pairs), 6)
    sample(model, x, temp=1.0, gen=None)              continue the prompts x by four tokens; temp 0 means greedy
                                                      (always the most likely token); after "$" the row is padded
    answers(seqs)                                     the answer text of each row ("52"), or None if no "$" came
    is_carry(pairs)                                   which problems need a carry from the units to the tens
    make_pretrained(path)                             pretrain on the text (supervised, the answer tokens only) and
                                                      save; tools/make_models.py calls it (about 2 minutes)
    load(path=None)                                   the pretrained model of the course (models/adder.pt)
"""
import os
import sys

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import rl  # noqa: E402

VOCAB = list("0123456789+=$")
PAD = len(VOCAB)              # 13: fills a row after its "$"; never sampled
NTOK = len(VOCAB)             # 13 real tokens
T = 6                         # every prompt is "aa+bb="
L = 10                        # the longest sequence, "99+99=198$"
_ID = {c: i for i, c in enumerate(VOCAB)}


def encode(text):
    return [_ID[c] for c in text]


def decode(row):
    return "".join(VOCAB[i] for i in row if i < NTOK)


class Block(nn.Module):
    """A pre-norm transformer block: causal self-attention, then a two-layer MLP, each added to its input."""

    def __init__(self, d, heads):
        super().__init__()
        self.heads = heads
        self.ln1 = nn.LayerNorm(d)
        self.qkv = nn.Linear(d, 3 * d)
        self.proj = nn.Linear(d, d)
        self.ln2 = nn.LayerNorm(d)
        self.mlp = nn.Sequential(nn.Linear(d, 4 * d), nn.GELU(), nn.Linear(4 * d, d))

    def forward(self, x):
        B, n, d = x.shape
        q, k, v = self.qkv(self.ln1(x)).split(d, dim=2)
        q, k, v = (z.view(B, n, self.heads, d // self.heads).transpose(1, 2) for z in (q, k, v))
        att = F.scaled_dot_product_attention(q, k, v, is_causal=True)      # each position sees itself and earlier
        x = x + self.proj(att.transpose(1, 2).reshape(B, n, d))
        return x + self.mlp(self.ln2(x))


class Adder(nn.Module):
    def __init__(self, d=64, heads=4, layers=2):
        super().__init__()
        self.tok = nn.Embedding(NTOK + 1, d)
        self.pos = nn.Embedding(L, d)
        self.blocks = nn.ModuleList([Block(d, heads) for _ in range(layers)])
        self.ln = nn.LayerNorm(d)
        self.head = nn.Linear(d, NTOK + 1)

    def forward(self, x):
        h = self.tok(x) + self.pos(torch.arange(x.shape[1]))
        for b in self.blocks:
            h = b(h)
        return self.head(self.ln(h))


def split():
    pairs = [(a, b) for a in range(100) for b in range(100)]
    order = rl.rng(603).permutation(len(pairs))
    pairs = [pairs[i] for i in order]
    return pairs[:8000], pairs[8000:]


def is_carry(pairs):
    return np.array([a % 10 + b % 10 >= 10 for a, b in pairs])


def pretraining_text(pairs, slip=0.6, seed=603):
    g = rl.rng(seed)
    out = []
    for (a, b), carry in zip(pairs, is_carry(pairs)):
        c = a + b - 10 if carry and g.random() < slip else a + b
        out.append("%02d+%02d=%d$" % (a, b, c))
    return out


def _pad(rows):
    x = torch.full((len(rows), L), PAD, dtype=torch.long)
    for i, r in enumerate(rows):
        x[i, :len(r)] = torch.tensor(r)
    return x


def prompts(pairs):
    return torch.tensor([encode("%02d+%02d=" % (a, b)) for a, b in pairs], dtype=torch.long)


@torch.no_grad()
def sample(model, x, temp=1.0, gen=None):
    done = torch.zeros(len(x), dtype=torch.bool)
    for _ in range(L - T):
        logits = model(x)[:, -1, :NTOK]                       # the scores of the next token (PAD left out)
        if temp == 0:
            nxt = logits.argmax(-1)
        else:
            nxt = torch.multinomial(F.softmax(logits / temp, -1), 1, generator=gen).squeeze(1)
        nxt = torch.where(done, torch.full_like(nxt, PAD), nxt)
        x = torch.cat([x, nxt[:, None]], 1)
        done |= nxt == _ID["$"]
    return x


def answers(seqs):
    out = []
    for row in seqs[:, T:].tolist():
        text = decode(row)
        out.append(text.split("$")[0] if "$" in text else None)
    return out


def make_pretrained(path, seed=603, epochs=40, batch=128, lr=3e-3):
    train, test = split()
    text = pretraining_text(train)
    x = _pad([encode(s) for s in text])
    target = x[:, 1:]
    answer = torch.zeros_like(target, dtype=torch.bool)       # learn the answer tokens, not the prompt
    answer[:, T - 1:] = target[:, T - 1:] != PAD
    rl.seed(seed)
    model = Adder()
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=0.01)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, lr, total_steps=epochs * ((len(x) + batch - 1) // batch))
    for ep in range(epochs):
        order = torch.randperm(len(x))
        for k in range(0, len(x), batch):
            i = order[k:k + batch]
            logits = model(x[i, :-1])
            loss = F.cross_entropy(logits[answer[i]], target[i][answer[i]])
            opt.zero_grad()
            loss.backward()
            opt.step()
            sched.step()
        if ep % 10 == 9:
            print("  pretraining: epoch %d, loss on the answer tokens %.3f" % (ep + 1, loss.item()), flush=True)
    model.eval()
    torch.save(model.state_dict(), path)
    return model


def load(path=None):
    model = Adder()
    model.load_state_dict(torch.load(path or rl.model_path("adder.pt"), weights_only=True))
    return model.eval()
