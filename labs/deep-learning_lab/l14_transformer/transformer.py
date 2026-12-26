"""transformer.py (Lab 14): the transformer encoder, built from the attention of Lab 13 (common/attn.py), and a
classifier of ingredient lists for NOVA 4. At the end, once, the locked test set of the food data.

    sinusoidal(T, d)            the T x d table of sine and cosine positions
    FeedForward(d, hidden, p)   the position-wise network: linear, GELU, linear, dropout
    Block(d, h, hidden, p)      the pre-norm block: x + attention(LN(x)), then x + feed-forward(LN(x))
    to_torch(block)             the same block as an nn.TransformerEncoderLayer with the same weights
    Encoder(V, d, h, layers, hidden, max_len, pos, p)   embeddings + positions, blocks, a final layer norm, the mean
                                of the real tokens, one logit
    n_params(V, d, h, layers, hidden, max_len, pos)     the number of parameters of an Encoder, by formula
    test_once(model, vocab, dev)  the food test set (given; once, at the end)
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
from torch import nn  # noqa: E402

import attn  # noqa: E402
import text  # noqa: E402
import train as T  # noqa: E402


def sinusoidal(T_, d):
    """PE[t, 2i] = sin(t / 10000^(2i / d)), PE[t, 2i + 1] = cos(t / 10000^(2i / d)) for t = 0 .. T_ - 1 and
    i = 0 .. d/2 - 1 (d even). Return a float32 T_ x d tensor. Build it with broadcasting, not loops."""
    # TODO 14.1: Sinusoidal positions
    raise NotImplementedError("TODO 14.1")


class FeedForward(nn.Module):
    """self.net = nn.Sequential(nn.Linear(d, hidden), nn.GELU(), nn.Linear(hidden, d), nn.Dropout(p))."""
    # TODO 14.2: The feed-forward network of a block
    def __init__(self, d, hidden, p=0.1):
        super().__init__()
        raise NotImplementedError("TODO 14.2")


class Block(nn.Module):
    """self.ln1 = nn.LayerNorm(d); self.att = attn.MultiHead(d, h); self.drop = nn.Dropout(p); self.ln2 =
    nn.LayerNorm(d); self.ff = FeedForward(d, hidden, p). forward(x, mask=None): x = x + drop(att(ln1(x), mask));
    x = x + ff(ln2(x)); return x. The norm comes BEFORE each sub-layer (pre-norm), so the residual path from the
    input to the output is never normalised."""
    # TODO 14.3: The pre-norm transformer block
    def __init__(self, d, h, hidden, p=0.1):
        super().__init__()
        raise NotImplementedError("TODO 14.3")


def to_torch(block):
    """An nn.TransformerEncoderLayer(d, h, hidden, dropout=0.0, activation="gelu", batch_first=True,
    norm_first=True) with the weights of block copied in: self_attn.in_proj_weight and in_proj_bias from att.qkv,
    self_attn.out_proj from att.out, linear1 and linear2 from ff.net[0] and ff.net[2], norm1 and norm2 from ln1
    and ln2. Return it in evaluation mode."""
    # TODO 14.4: The same block in PyTorch's names
    raise NotImplementedError("TODO 14.4")


class Encoder(nn.Module):
    """self.emb = nn.Embedding(V, d, padding_idx=0). Positions, by pos: "sinusoidal" (self.register_buffer("pe",
    sinusoidal(max_len, d)): saved, not learnt), "learnt" (self.pe = nn.Parameter(torch.zeros(max_len, d)) with
    nn.init.normal_(std=0.02)) or None (no positions). self.blocks = nn.ModuleList of layers Blocks; self.ln =
    nn.LayerNorm(d); self.out = nn.Linear(d, 1); self.drop = nn.Dropout(p).
    forward(ids, lengths): keep = attn.padding_mask; x = drop(emb(ids) + pe[:T]) (no pe when pos is None); every
    block with the mask keep[:, None, None, :]; x = ln(x); the mean of x over the real tokens; one logit per list."""
    # TODO 14.5: The encoder classifier
    def __init__(self, V, d=64, h=4, layers=2, hidden=128, max_len=200, pos="sinusoidal", p=0.1):
        super().__init__()
        raise NotImplementedError("TODO 14.5")


def n_params(V, d, h, layers, hidden, max_len, pos):
    """The number of learnt numbers of Encoder(V, d, h, layers, hidden, max_len, pos), by formula: embeddings;
    learnt positions (only when pos == "learnt"); for each block two layer norms, the qkv and output projections,
    the two linear layers of the feed-forward network (all with biases); the final layer norm; the output layer.
    (h does not appear: the heads split d, they do not add parameters.)"""
    # TODO 14.6: Counting the parameters by formula
    raise NotImplementedError("TODO 14.6")


@torch.no_grad()
def test_once(model, vocab, dev, max_len=200):
    """Given: the loss and the accuracy on the locked test set of the food data (CRC-32 rule of the earlier
    courses). Run it once, on the model chosen with the validation set."""
    return T.evaluate(model, text.loader(text.nova_test(vocab, max_len), 256), nn.BCEWithLogitsLoss(), dev)
