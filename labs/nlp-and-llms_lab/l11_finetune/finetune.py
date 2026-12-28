"""finetune.py (Lab 11): the course's foodbert, pretrained by filling in masked words, put to work: masking by hand,
fill-in-the-blank, and fine-tuning for the food groups against the same network trained from scratch.

    mask_tokens(ids, special, mask_id, V, p, gen)   BERT's masking: inputs and labels for masked language modelling
    fill_mask(model, tok, text, k)                  the k most probable words for the [MASK] of a text
    Classifier(encoder, n_classes, dropout)         an encoder, mean pooling and a linear layer
    fine_tune(model, tok, texts, labels, ...)       AdamW with warm-up and linear decay; returns the losses
    predict(model, tok, texts)                      the class number of each text
    from_scratch(model)                             a copy of an encoder's architecture with fresh random weights
"""
import math
import os
import sys

import torch
from torch import nn

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from search_given import mean_pool  # noqa: E402  (Lab 5, given)


def mask_tokens(ids, special, mask_id, V, p=0.15, gen=None):
    """ids: (B, T) token ids; special: (B, T) bool, True for [CLS], [SEP] and padding, which are never chosen.
    Choose each other position with probability p (torch.rand with gen). Of the chosen: 80% become mask_id, 10% a
    random token 0..V-1, 10% stay. Draw, in this order: the uniform numbers that choose, the uniform numbers that
    split 80/10/10 (below 0.8: mask; 0.8 to 0.9: random; else keep), then the random tokens (torch.randint with
    gen). Returns (inputs, labels): labels are the original ids at chosen positions and -100 elsewhere."""
    # TODO 11.1: Masking
    raise NotImplementedError("TODO 11.1")


@torch.no_grad()
def fill_mask(model, tok, text, k=5):
    """text holds one tok.mask_token. Run the masked-LM model and return the k most probable tokens at that
    position with their probabilities (softmax of the scores), as [(token, probability)], most probable first."""
    # TODO 11.2: Filling in the blank
    raise NotImplementedError("TODO 11.2")


class Classifier(nn.Module):
    """encoder (a BertModel); scores = linear(dropout(mean_pool(last_hidden_state, attention_mask)))."""

    def __init__(self, encoder, n_classes, dropout=0.1):
        super().__init__()
        self.encoder = encoder
        self.drop = nn.Dropout(dropout)
        self.head = nn.Linear(encoder.config.hidden_size, n_classes)

    def forward(self, input_ids, attention_mask, **kw):
        # TODO 11.3: A classifier on an encoder
        raise NotImplementedError("TODO 11.3")


def fine_tune(model, tok, texts, labels, epochs=3, batch=32, lr=5e-5, head_lr=1e-3, max_length=128, seed=0,
              train_encoder=True, device="cpu"):
    """Train model (a Classifier) on texts and labels (ints): AdamW with lr for the encoder and head_lr for the
    head (weight decay 0.01); the encoder frozen (requires_grad False) when train_encoder is False; each epoch in
    a new random order (torch.randperm with a generator seeded with seed); the learning rate rises over the first
    10% of the steps and falls linearly to 0; cross-entropy loss; gradient norm clipped to 1. Returns the list of
    losses; leaves the model in evaluation mode."""
    # TODO 11.4: Fine-tuning
    raise NotImplementedError("TODO 11.4")


@torch.no_grad()
def predict(model, tok, texts, batch=64, max_length=128, device="cpu"):
    """The argmax class of each text, as a list of ints."""
    # TODO 11.5: Predicting
    raise NotImplementedError("TODO 11.5")


def from_scratch(encoder, seed=0):
    """A new model of the same class and configuration as encoder, built after torch.manual_seed(seed): the same
    network with fresh random weights, as the pretraining started from."""
    # TODO 11.6: The same network, not pretrained
    raise NotImplementedError("TODO 11.6")
