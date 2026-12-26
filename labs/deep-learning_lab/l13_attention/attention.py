"""attention.py (Lab 13): attention written by hand and checked against PyTorch, then used to read ingredient lists.

    attention(q, k, v, mask)        scaled dot-product attention: (the outputs, the weights)
    padding_mask(lengths, T)        B x T, True at the real tokens of each list
    causal_mask(T)                  T x T, True where a position may look (itself and the positions before it)
    MultiHead(d, h)                 multi-head self-attention: one projection to queries, keys and values, h heads,
                                    an output projection; the same numbers as nn.MultiheadAttention
    AttentionPool(d)                a learnt query that weighs the tokens of a list: (the pooled vector, the weights)
    AttnClassifier(V, d, h)         embeddings, one multi-head self-attention layer (residual, layer norm),
                                    attention pooling, one logit for NOVA 4
    top_tokens(model, vocab, items, dev, k)   the tokens that most often get the largest pooling weight
"""
import collections
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
from torch import nn  # noqa: E402

import text  # noqa: E402


def attention(q, k, v, mask=None):
    """q: ... x Tq x d, k: ... x Tk x d, v: ... x Tk x dv; mask (optional): a bool tensor that broadcasts to
    ... x Tq x Tk, True where the query may look at the key. Scores q k^T / sqrt(d); masked scores set to -inf;
    softmax over the keys. Return (weights @ v, weights)."""
    # TODO 13.1: Scaled dot-product attention
    raise NotImplementedError("TODO 13.1")


def padding_mask(lengths, T):
    """A B x T bool tensor: True at positions 0 to lengths[b] - 1 of row b (the real tokens), False at the padding.
    One comparison of torch.arange(T) with lengths, no loop."""
    # TODO 13.2: The padding mask
    raise NotImplementedError("TODO 13.2")


def causal_mask(T, device=None):
    """A T x T bool tensor: True on and below the diagonal (position i may look at positions 0 to i)."""
    # TODO 13.3: The causal mask
    raise NotImplementedError("TODO 13.3")


class MultiHead(nn.Module):
    """self.qkv = nn.Linear(d, 3 * d): one layer makes the queries, keys and values (in that order along its
    outputs); self.out = nn.Linear(d, d). forward(x, mask=None): x is B x T x d; split each of q, k, v into h heads
    of d // h numbers (B x h x T x d/h); attention in every head at once with your attention(); join the heads
    back to B x T x d; apply self.out. mask broadcasts to B x h x T x T (pass padding_mask(...)[:, None, None, :]
    or causal_mask(T)). Keep the weights of the last call in self.weights (B x h x T x T)."""
    # TODO 13.4: Multi-head self-attention
    def __init__(self, d, h):
        super().__init__()
        raise NotImplementedError("TODO 13.4")


class AttentionPool(nn.Module):
    """One learnt query self.q (nn.Parameter of d numbers, initialised with torch.randn(d) / sqrt(d)). forward(x,
    keep): x is B x T x d, keep a B x T bool mask (or None). The weights are the attention of the one query to the T
    tokens (your attention(), q of shape 1 x d broadcast over the batch, v = x); return (the pooled B x d, the
    weights B x T)."""
    # TODO 13.5: Attention pooling: a learnt query reads the list
    def __init__(self, d):
        super().__init__()
        raise NotImplementedError("TODO 13.5")


class AttnClassifier(nn.Module):
    """self.emb = nn.Embedding(V, d, padding_idx=0); self.att = MultiHead(d, h); self.norm = nn.LayerNorm(d);
    self.pool = AttentionPool(d); self.out = nn.Linear(d, 1). forward(ids, lengths): keep = padding_mask; x =
    emb(ids); x = norm(x + att(x, keep[:, None, None, :])); pooled, w = pool(x, keep); keep w in
    self.pool_weights; return out(pooled) as B logits. (No positions yet: that is Lab 14.)"""
    # TODO 13.6: A classifier that attends
    def __init__(self, V, d=64, h=4):
        super().__init__()
        raise NotImplementedError("TODO 13.6")


@torch.no_grad()
def top_tokens(model, vocab, items, dev, k=10):
    """model.eval(). For every list of items (text.loader(items, 256)), the token with the largest pooling weight
    (model.pool_weights after a forward pass); count those tokens (as strings, vocab.itos) with a
    collections.Counter. Return its k most common (token, count) pairs."""
    # TODO 13.7: What the pooling looks at
    raise NotImplementedError("TODO 13.7")
