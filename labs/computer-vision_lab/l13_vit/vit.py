"""vit.py (Lab 13): the vision transformer (Dosovitskiy and others, 2021) in small, and how to teach it.

    patchify(x, p)                 the image cut into p x p patches, each a vector of C p p numbers
    sincos_2d(h, w, dim)           fixed 2-D positions: sines and cosines of the column and of the row
    Attention(dim, heads)          multi-head self-attention, by hand; keeps its attention weights
    ViT(...)                       patches -> linear embedding -> + positions -> [CLS] -> blocks -> head
    distill_loss(s, t, y, T, a)    learning from a teacher's softened scores as well as from the labels
    rollout(attns)                 attention rollout: how much each patch flows into [CLS] through all the layers
"""
import math

import torch
import torch.nn.functional as F
from torch import nn


def patchify(x, p):
    """x (N, C, H, W), H and W multiples of p. Return (N, L, C p p), L = (H / p)(W / p): patches in reading order
    (row by row), each flattened in the order (channel, row in the patch, column in the patch), which is the order
    of the weights of nn.Conv2d(C, D, p, stride=p). Only view and permute: no loop."""
    # TODO 13.1: Patches
    raise NotImplementedError("TODO 13.1")


def sincos_2d(h, w, dim, base=10000.0):
    """(h w, dim) fixed positions for an h x w grid of patches in reading order; dim a multiple of 4. The first half
    encodes the column x, the second half the row y; each half is [sin(pos omega_0), ..., sin(pos omega_(q-1)),
    cos(pos omega_0), ..., cos(pos omega_(q-1))] with q = dim / 4 and omega_k = 1 / base^(k / q)."""
    # TODO 13.2: 2-D sine-cosine positions
    raise NotImplementedError("TODO 13.2")


class Attention(nn.Module):
    def __init__(self, dim, heads):
        super().__init__()
        self.heads = heads
        self.qkv = nn.Linear(dim, 3 * dim)
        self.proj = nn.Linear(dim, dim)
        self.last = None                 # the attention weights of the last call, (N, heads, T, T)

    def forward(self, x):
        """x (N, T, dim). q, k, v = self.qkv(x) split in three along the last dimension; each viewed as (N, heads, T,
        dim / heads). Weights a = softmax(q k^T / sqrt(dim / heads)) over the last dimension (keep them in self.last,
        detached); out = a v, its heads joined back to (N, T, dim), then self.proj. Equals what
        F.scaled_dot_product_attention computes."""
        # TODO 13.3: Multi-head self-attention
        raise NotImplementedError("TODO 13.3")


class Block(nn.Module):
    """A pre-norm transformer block: x + attention(norm(x)), then x + MLP(norm(x)) (GELU, 4 times wider)."""

    def __init__(self, dim, heads):
        super().__init__()
        self.n1, self.n2 = nn.LayerNorm(dim), nn.LayerNorm(dim)
        self.attn = Attention(dim, heads)
        self.mlp = nn.Sequential(nn.Linear(dim, 4 * dim), nn.GELU(), nn.Linear(4 * dim, dim))

    def forward(self, x):
        x = x + self.attn(self.n1(x))
        return x + self.mlp(self.n2(x))


class ViT(nn.Module):
    """A small vision transformer: image size `size`, patches p x p, width dim, depth blocks, heads heads."""

    def __init__(self, num_classes=37, size=64, p=8, dim=192, depth=6, heads=3):
        super().__init__()
        self.p = p
        self.embed = nn.Conv2d(3, dim, p, stride=p)           # the same as a linear layer on patchify(x, p)
        self.register_buffer("pos", sincos_2d(size // p, size // p, dim)[None], persistent=False)
        self.cls = nn.Parameter(torch.zeros(1, 1, dim))
        self.blocks = nn.ModuleList([Block(dim, heads) for _ in range(depth)])
        self.norm = nn.LayerNorm(dim)
        self.head = nn.Linear(dim, num_classes)
        nn.init.trunc_normal_(self.cls, std=0.02)
        self.apply(self._init)

    @staticmethod
    def _init(m):
        if isinstance(m, nn.Linear):
            nn.init.trunc_normal_(m.weight, std=0.02)
            nn.init.zeros_(m.bias)

    def forward(self, x):
        """embed (N, dim, h, w) -> flatten to tokens (N, h w, dim) in reading order -> add self.pos -> put self.cls
        (expanded to the batch) in front -> each block -> norm -> head of token 0 (the [CLS] token)."""
        # TODO 13.4: The vision transformer
        raise NotImplementedError("TODO 13.4")


def distill_loss(student, teacher, y, T=4.0, alpha=0.5):
    """Knowledge distillation (Hinton, Vinyals and Dean, 2015): alpha CE(student, y) + (1 - alpha) T^2 KL(p_T || q_T),
    p_T = softmax(teacher / T), q_T = softmax(student / T), the KL divergence summed over the classes and averaged
    over the batch (F.kl_div with log q_T, p_T and reduction "batchmean"). The T^2 keeps the gradients of the soft part
    the same size whatever T is."""
    # TODO 13.5: The distillation loss
    raise NotImplementedError("TODO 13.5")


def rollout(attns):
    """attns: the attention weights of each block, (N, heads, T, T), first block first. Attention rollout (Abnar and
    Zuidema, 2020): for each block, A = the mean over the heads, plus the identity (the skip connection), each row
    divided by its sum; multiply these matrices from the first block to the last (R = A_l ... A_2 A_1). Return
    R[:, 0, 1:], (N, T - 1): how much each patch contributes to [CLS] at the end."""
    # TODO 13.6: Attention rollout
    raise NotImplementedError("TODO 13.6")
