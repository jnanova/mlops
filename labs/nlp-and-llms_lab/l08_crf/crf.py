"""crf.py (Lab 8): names of people, places and organisations: BIO tags, scoring by spans, and a linear-chain
conditional random field on top of a bidirectional LSTM, in PyTorch.

    read_iob2(path)                   the sentences of a file of the Universal NER project: (words, tags)
    spans(tags)                       the named entities of a BIO sequence as (type, start, end)
    span_prf(gold, pred)              precision, recall and F1 over entities: a span counts only if exactly right
    shape(word)                       the shape of a word: "Xxxx", "dd", "XX"...: the case and digits it shows
    crf_score(em, tags, mask, crf)    the score of given tag sequences: emissions plus transitions
    crf_log_z(em, mask, crf)          the log of the sum of exp(score) over every tag sequence (forward algorithm)
    crf_decode(em, mask, crf)         the best tag sequence of each sentence (Viterbi)
    Tagger(n_words, n_shapes, n_tags, use_crf)   embeddings of word and shape, a BiLSTM, emissions, and a CRF
"""
import gzip

import torch
from torch import nn


def read_iob2(path):
    """A list of (words, tags), one per sentence: lines "number<TAB>word<TAB>tag<TAB>..." ; "#" lines are comments;
    a blank line ends a sentence."""
    # TODO 8.1: Reading the entities
    raise NotImplementedError("TODO 8.1")


def spans(tags):
    """The set of entities (type, start, end) of a BIO sequence, end not included. B-X starts an entity of type X;
    I-X continues the entity before it if that is of type X, and otherwise starts one (as the conlleval script
    does); O, or a tag of another type, ends it."""
    # TODO 8.2: From tags to spans
    raise NotImplementedError("TODO 8.2")


def span_prf(gold, pred):
    """gold, pred: lists of tag sequences. Over all sentences, the entities of pred that are in gold (same type,
    same start, same end) are the true positives. Returns (precision, recall, F1), each 0 when undefined."""
    # TODO 8.3: Precision, recall and F1 of entities
    raise NotImplementedError("TODO 8.3")


def shape(word):
    """Each upper-case letter as "X", lower-case letter as "x", digit as "d", any other character kept; then runs of
    the same letter cut to at most 2: "Iguazu" -> "Xxx", "IBM" -> "XX", "2024" -> "dd", "e-mail" -> "x-xx"."""
    # TODO 8.4: Word shapes
    raise NotImplementedError("TODO 8.4")


class CRF(nn.Module):
    """The parameters of a linear-chain CRF over K tags: trans[i, j], the score of tag j after tag i; start[j] and
    end[j], of a sentence starting or ending with tag j. All start at zero."""

    def __init__(self, K):
        super().__init__()
        self.trans = nn.Parameter(torch.zeros(K, K))
        self.start = nn.Parameter(torch.zeros(K))
        self.end = nn.Parameter(torch.zeros(K))


def crf_score(em, tags, mask, crf):
    """em: (B, T, K) emission scores; tags: (B, T) long; mask: (B, T) bool, True for real words (the first word of
    every sentence is real, and the real words come first). The score of each sentence's tags: start[y_0] +
    sum over real words of em[t, y_t] + sum over pairs of real words of trans[y_(t-1), y_t] + end[y_last].
    Returns (B,)."""
    # TODO 8.5: The score of a tag sequence
    raise NotImplementedError("TODO 8.5")


def crf_log_z(em, mask, crf):
    """The log of the sum, over all K^n tag sequences of each sentence, of exp(score): the forward algorithm.
    a = start + em[:, 0]; for t = 1..T-1, where mask[:, t]: a_j = logsumexp_i(a_i + trans[i, j]) + em[:, t, j]
    (elsewhere a stays as it was); finally logsumexp_j(a_j + end[j]). Returns (B,)."""
    # TODO 8.6: The partition function
    raise NotImplementedError("TODO 8.6")


def crf_decode(em, mask, crf):
    """The best tag sequence of each sentence (Viterbi, as in Lab 7 with sums of scores in place of log
    probabilities), as a list of lists of tag numbers, each as long as its sentence."""
    # TODO 8.7: Decoding
    raise NotImplementedError("TODO 8.7")


class Tagger(nn.Module):
    """Embeddings of the word (lower case, dim 100) and of its shape (dim 20), joined; a two-way LSTM of 128 units
    each way; a linear layer to K emission scores. With use_crf, a CRF on top: loss = mean of log Z - score;
    without, the loss is the cross-entropy of each word's tag (padding left out)."""

    def __init__(self, n_words, n_shapes, n_tags, use_crf=True):
        super().__init__()
        self.words = nn.Embedding(n_words, 100, padding_idx=0)
        self.shapes = nn.Embedding(n_shapes, 20, padding_idx=0)
        self.lstm = nn.LSTM(120, 128, batch_first=True, bidirectional=True)
        self.out = nn.Linear(256, n_tags)
        self.crf = CRF(n_tags) if use_crf else None

    def emissions(self, w, s):
        h, _ = self.lstm(torch.cat([self.words(w), self.shapes(s)], dim=-1))
        return self.out(h)

    def loss(self, w, s, tags, mask):
        # TODO 8.8: The loss of the tagger
        raise NotImplementedError("TODO 8.8")

    @torch.no_grad()
    def predict(self, w, s, mask):
        em = self.emissions(w, s)
        if self.crf is not None:
            return crf_decode(em, mask, self.crf)
        best = em.argmax(-1)
        return [best[b, :int(mask[b].sum())].tolist() for b in range(len(w))]
