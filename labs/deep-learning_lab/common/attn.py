"""attn.py: attention, given from Lab 14 on (you write it yourself in Lab 13, steps 13.1 to 13.4).

    attention(q, k, v, mask)   scaled dot-product attention: (outputs, weights); mask True where a query may look
    padding_mask(lengths, T)   B x T, True at the real tokens
    causal_mask(T)             T x T, True on and below the diagonal
    MultiHead(d, h)            multi-head self-attention (qkv: one nn.Linear(d, 3d); out: nn.Linear(d, d));
                               forward(x, mask); the weights of the last call in .weights
"""
import math

import torch
from torch import nn


def attention(q, k, v, mask=None):
    s = q @ k.transpose(-2, -1) / math.sqrt(q.shape[-1])
    if mask is not None:
        s = s.masked_fill(~mask, float("-inf"))
    w = torch.softmax(s, dim=-1)
    return w @ v, w


def padding_mask(lengths, T):
    return torch.arange(T, device=lengths.device)[None, :] < lengths[:, None]


def causal_mask(T, device=None):
    return torch.tril(torch.ones(T, T, dtype=torch.bool, device=device))


class MultiHead(nn.Module):
    def __init__(self, d, h):
        super().__init__()
        assert d % h == 0, "d must be a multiple of h"
        self.d, self.h = d, h
        self.qkv = nn.Linear(d, 3 * d)
        self.out = nn.Linear(d, d)
        self.weights = None

    def forward(self, x, mask=None):
        B, T, d = x.shape
        q, k, v = self.qkv(x).split(d, dim=-1)
        q, k, v = (z.view(B, T, self.h, d // self.h).transpose(1, 2) for z in (q, k, v))
        o, self.weights = attention(q, k, v, mask)
        return self.out(o.transpose(1, 2).reshape(B, T, d))
