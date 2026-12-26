"""pretrain.py (Lab 10): what pretraining a language model takes: a tokeniser trained with a library, documents
packed into blocks, the parameters of a Llama-style model counted by hand, the compute of training, a scaling law
fitted to small models, and perplexity.

    train_tokenizer(texts, V)       a byte-level BPE tokeniser of V entries, with the tokenizers library
    pack(docs, T, eos)              token lists joined with eos between them and cut into blocks of T
    llama_params(c)                 the number of parameters of a LlamaForCausalLM with config c, by formula
    train_flops(N, D)               about 6 N D: the arithmetic of training N parameters on D tokens
    tiny_gpt(d, layers, V)          a small Llama-style configuration for the scaling experiment
    train_lm(model, blocks, steps)  a short run of AdamW on random batches of blocks; returns the losses
    fit_power_law(N, L)             (a, alpha, E) of L(N) = a N^-alpha + E, least squares
    perplexity(model, blocks)       exp of the mean loss per predicted token
"""
import math

import numpy as np
import torch


def train_tokenizer(texts, V=2000):
    """A tokenizers.Tokenizer: a BPE model; ByteLevel pre-tokeniser (add_prefix_space=False) and decoder; trained
    by trainers.BpeTrainer(vocab_size=V, special_tokens=["<|endoftext|>"], initial_alphabet=
    ByteLevel.alphabet(), show_progress=False) on texts."""
    # TODO 10.1: A tokeniser from a library
    raise NotImplementedError("TODO 10.1")


def pack(docs, T, eos):
    """docs: lists of token ids. Join them into one stream with eos after each document, cut the stream into
    blocks of T (the last part, shorter than T, is dropped), and return a (n, T) LongTensor. A causal model trained
    on a block predicts tokens 2..T from the ones before them."""
    # TODO 10.2: Packing
    raise NotImplementedError("TODO 10.2")


def llama_params(c):
    """The parameters of LlamaForCausalLM(c), with d = hidden_size, f = intermediate_size, L layers, h = d /
    num_attention_heads per head and kv = num_key_value_heads: the embedding V d; in each layer the attention
    projections q and o (d x d each) and k and v (d x kv h each), the MLP's gate, up (d x f each) and down
    (f x d), and two RMSNorm weights (d each); the final norm (d); and the output layer V d unless
    tie_word_embeddings. (Llama's linear layers have no biases.)"""
    # TODO 10.3: Counting the parameters
    raise NotImplementedError("TODO 10.3")


def train_flops(N, D):
    """The usual estimate of the floating-point operations to train N parameters on D tokens: 6 N D (2 N D for the
    forward pass, twice that for the backward pass)."""
    # TODO 10.4: The compute of training
    raise NotImplementedError("TODO 10.4")


def tiny_gpt(d, layers, V):
    """A LlamaConfig for the scaling experiment: hidden_size d, intermediate_size 4 d, num_hidden_layers layers,
    num_attention_heads = num_key_value_heads = max(1, d // 32), max_position_embeddings 256, vocab_size V,
    tie_word_embeddings True, eos_token_id 0, pad_token_id 0, bos_token_id None."""
    from transformers import LlamaConfig
    heads = max(1, d // 32)
    return LlamaConfig(vocab_size=V, hidden_size=d, intermediate_size=4 * d, num_hidden_layers=layers,
                       num_attention_heads=heads, num_key_value_heads=heads, max_position_embeddings=256,
                       tie_word_embeddings=True, eos_token_id=0, pad_token_id=0, bos_token_id=None)


def train_lm(model, blocks, steps=300, batch=16, lr=3e-3, seed=0, device="cpu"):
    """steps of AdamW (lr, betas 0.9 and 0.95, weight decay 0.1) on batches of blocks drawn at random
    (torch.randint with a generator seeded with seed); the loss is model(input_ids=b, labels=b).loss; the learning
    rate rises linearly over the first 10% of the steps and then falls along a cosine to 10% of lr; the gradient
    norm is clipped to 1. Returns the list of losses."""
    # TODO 10.5: A short training run
    raise NotImplementedError("TODO 10.5")


def fit_power_law(N, L):
    """Fit L = a N^(-alpha) + E to the points by least squares: scipy.optimize.curve_fit of
    L = a' (N / N0)^(-alpha) + E, with N0 the smallest N (which keeps the numbers near 1), starting from
    a' = L[0] - min(L), alpha = 0.3, E = 0.9 min(L), with bounds a', alpha, E >= 0; then a = a' N0^alpha.
    Returns (a, alpha, E) as floats."""
    # TODO 10.6: A scaling law
    raise NotImplementedError("TODO 10.6")


@torch.no_grad()
def perplexity(model, blocks, batch=16, device="cpu"):
    """exp(the mean over all predicted tokens of the loss): each block of T predicts T - 1 tokens, so weigh each
    batch's model(input_ids=b, labels=b).loss by its number of predicted tokens."""
    # TODO 10.7: Perplexity
    raise NotImplementedError("TODO 10.7")
