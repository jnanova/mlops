"""charlm.py (Lab 12): a language model predicts the next symbol of a text from the ones before it. Here the
symbols are characters and the text is every ingredient list of the training products, one per line. The model is
measured in bits per character on the validation lists, against counting models (unigram and bigram), and then
writes new lists, one character at a time.

    stream(split)                     the lists of a split joined by newlines into one string (given)
    CharVocab(text)                   character <-> id for the characters of text; encode, decode, len
    ngram_bits(train, val, n)         bits per character of an add-one n-gram model (n = 1 or 2) on val
    batches(ids, B, T, gen)           B windows of T + 1 characters at random places: inputs and targets
    CharGRU(V, d, H, layers)          embedding, GRU, linear: the logits of the next character at every position
    bits_per_char(model, ids, T, dev) the mean cross-entropy on a whole stream, in bits per character
    sample(model, vocab, prompt, n, temperature, top_k, gen)   n new characters after a prompt
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
from torch import nn  # noqa: E402

import dl  # noqa: E402


def stream(split):
    """Given: every list of ingredients of the products of a split, as the lab reads it (lower case, printable
    ASCII), joined into one string, one list per line, ending with a newline."""
    d = dl.food_split(dl.food(), split)
    return "\n".join(d["ingredients"].dropna()) + "\n"


class CharVocab:
    """self.itos: the sorted list of the different characters of text; self.stoi: char -> id. encode(s): a
    LongTensor of the ids of s (raise KeyError for a character not in the vocabulary); decode(ids): the string;
    len(v): the number of characters."""
    # TODO 12.1: The vocabulary of characters
    def __init__(self, text):
        raise NotImplementedError("TODO 12.1")


def ngram_bits(train, val, n, V):
    """An n-gram model with add-one smoothing over V symbols, counted on the string train and measured on the
    string val. n = 1: P(c) = (count(c) + 1) / (len(train) + V). n = 2: P(c | p) = (count(p c) + 1) /
    (count(p as a first symbol) + V), the first character of val given by the unigram model. Return the mean of
    -log2 P over the characters of val."""
    # TODO 12.2: Counting models: the baselines
    raise NotImplementedError("TODO 12.2")


def batches(ids, B, T, gen):
    """B starting points s drawn with torch.randint(0, len(ids) - T - 1, (B,), generator=gen); x[b] = ids[s : s +
    T] and y[b] = ids[s + 1 : s + T + 1]: each target is the character after its input. Return (x, y), B x T each.
    Build an index matrix s[:, None] + torch.arange(T) instead of a loop."""
    # TODO 12.3: Windows of text: inputs and next characters
    raise NotImplementedError("TODO 12.3")


class CharGRU(nn.Module):
    """self.emb = nn.Embedding(V, d); self.gru = nn.GRU(d, H, layers, batch_first=True); self.out = nn.Linear(H, V).
    forward(x, h=None): returns (logits B x T x V, the GRU's final state h)."""
    # TODO 12.4: The language model: embedding, GRU, linear
    def __init__(self, V, d=64, H=256, layers=1):
        super().__init__()
        raise NotImplementedError("TODO 12.4")


@torch.no_grad()
def bits_per_char(model, ids, T, dev):
    """model.eval(). Walk through the whole stream ids in consecutive pieces of T characters (inputs ids[i : i +
    T], targets ids[i + 1 : i + T + 1], the last piece shorter), as one sequence (batch of 1), carrying the GRU
    state h from piece to piece so that nothing is forgotten at a boundary. Add up the cross-entropy (reduction
    "sum") of every target; return the total / the number of targets / ln 2."""
    # TODO 12.5: Bits per character on a whole stream
    raise NotImplementedError("TODO 12.5")


@torch.no_grad()
def sample(model, vocab, prompt, n, temperature=1.0, top_k=None, gen=None, dev="cpu"):
    """model.eval(). Run the prompt through the model to get the state h and the logits of its last position. Then n
    times: divide the logits by temperature; if top_k, set every logit below the k-th largest to -inf; draw one id
    with torch.multinomial(softmax(logits), 1, generator=gen) (on the CPU); append it; feed it alone (1 x 1) with h
    to get the next logits and h. Return the prompt followed by the n new characters, as a string."""
    # TODO 12.6: Writing: sampling with temperature and top-k
    raise NotImplementedError("TODO 12.6")
