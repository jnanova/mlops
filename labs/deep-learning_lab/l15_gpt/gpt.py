"""gpt.py (Lab 15): a small GPT, a decoder-only transformer, trained on the characters of the ingredient lists of
Lab 12, and a key-value cache that makes writing faster without changing what is written.

    CausalSelfAttention(d, h)   multi-head self-attention in which no position sees the future; forward(x, cache)
                                returns (y, the new cache): the keys and values of every position so far
    GPTBlock(d, h, hidden, p)   pre-norm: x + attention(LN(x)), x + MLP(LN(x)); passes the cache through
    GPT(V, d, h, layers, hidden, ctx, p)   token and position embeddings, the blocks, a final layer norm, and an
                                output layer that shares its weights with the token embedding
    configure(model, lr, wd, warmup, total)   AdamW with weight decay on the matrices only, and warm-up + cosine
    generate(model, ids, n, temperature, top_k, gen, use_cache)   n new tokens, with or without the cache
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402
from torch import nn  # noqa: E402

import optimsched  # noqa: E402


class CausalSelfAttention(nn.Module):
    """self.qkv = nn.Linear(d, 3 * d); self.out = nn.Linear(d, d); h heads of d // h numbers.
    forward(x, cache=None): x is B x Tn x d, the Tn NEW positions. Make q, k, v (B x h x Tn x d/h). If cache is a
    pair (k_past, v_past) (B x h x Tp x d/h), put the past in front: k = cat(k_past, k), v = cat(v_past, v), along
    the positions. The new query i sits at position Tp + i, so it may look at keys 0 .. Tp + i: the mask is
    torch.ones(Tn, Tp + Tn, dtype=torch.bool).tril(Tp). Use F.scaled_dot_product_attention(q, k, v,
    attn_mask=mask). Return (out(the joined heads), (k, v))."""
    # TODO 15.1: Causal self-attention with a key-value cache
    def __init__(self, d, h):
        super().__init__()
        raise NotImplementedError("TODO 15.1")


class GPTBlock(nn.Module):
    """self.ln1, self.att = CausalSelfAttention(d, h), self.ln2, self.mlp = nn.Sequential(nn.Linear(d, hidden),
    nn.GELU(), nn.Linear(hidden, d)), self.drop = nn.Dropout(p). forward(x, cache=None): a, cache =
    att(ln1(x), cache); x = x + drop(a); x = x + drop(mlp(ln2(x))); return (x, cache)."""
    # TODO 15.2: The decoder block
    def __init__(self, d, h, hidden, p=0.1):
        super().__init__()
        raise NotImplementedError("TODO 15.2")


class GPT(nn.Module):
    """self.tok = nn.Embedding(V, d); self.pos = nn.Embedding(ctx, d); self.drop = nn.Dropout(p); self.blocks =
    nn.ModuleList of layers GPTBlocks; self.ln = nn.LayerNorm(d); self.head = nn.Linear(d, V, bias=False) with
    self.head.weight = self.tok.weight (one matrix, used twice: weight tying). self.ctx = ctx. Initialise every
    nn.Linear and nn.Embedding weight with normal(0, 0.02) and every bias with 0 (self.apply).
    forward(idx, caches=None): idx is B x T token ids; the positions are start .. start + T - 1, where start is
    the number of positions already in the cache (0 without one; caches[0][0].shape[2] with); raise ValueError
    if start + T > ctx. x = drop(tok(idx) + pos(positions)); each block gets its own cache (caches[i], or None);
    return (head(ln(x)) as B x T x V logits, the list of the blocks' new caches)."""
    # TODO 15.3: The GPT: embeddings, blocks, a tied output layer
    def __init__(self, V, d=128, h=4, layers=4, hidden=512, ctx=128, p=0.1):
        super().__init__()
        raise NotImplementedError("TODO 15.3")


def configure(model, lr, wd, warmup, total):
    """AdamW(groups, lr=lr, betas=(0.9, 0.95)) with two groups: every parameter with 2 or more dimensions (the
    matrices and the embeddings) with weight_decay wd, the rest (biases, layer-norm gains) with 0. A tied matrix
    appears once in model.parameters(), and must appear once here. Return (opt, a LambdaLR with
    optimsched.warmup_cosine(step, warmup, total))."""
    # TODO 15.4: The optimiser: decay for matrices only, warm-up and cosine
    raise NotImplementedError("TODO 15.4")


@torch.no_grad()
def generate(model, ids, n, temperature=1.0, top_k=None, gen=None, use_cache=True):
    """model.eval(); ids is a 1 x T0 LongTensor (the prompt); raise ValueError if T0 + n > model.ctx. n times: take the logits of the
    last position, divide by temperature, keep the top_k largest (the rest -inf) when top_k is given, draw one
    token with torch.multinomial(softmax, 1, generator=gen) on the CPU, and append it.
    Without the cache, every step runs the model on the whole sequence so far. With it, the first step runs the
    prompt and keeps the caches; every later step runs the ONE new token with the caches. Return the 1 x (T0 + n)
    sequence."""
    # TODO 15.5: Writing, with and without the cache
    raise NotImplementedError("TODO 15.5")
