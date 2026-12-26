"""tokens.py (Lab 10): text as numbers. The ingredient lists of the food data set are cut into tokens, the tokens
numbered by a vocabulary, the numbers padded into batches, and each number given a learnt vector, an embedding.
A bag of embeddings, the mean of the vectors of a list, is the first network for NOVA 4 from the ingredients.

    words(text)                    tokens: runs of letters, runs of digits, and each other visible character
    Vocab                          token <-> id, with <pad> = 0 and <unk> = 1; rare tokens become <unk>
    bpe_train(words, merges)       byte-pair encoding: the most frequent pair of symbols merged, again and again
    bpe_encode(word, merges)       a word cut into the subwords that the merges allow
    pad_batch(seqs, pad_id)        (ids, lengths): a B x T batch padded with pad_id, and the true lengths
    mask_of(lengths, T)            B x T booleans: True where a position holds a real token
    BagOfEmbeddings(V, d)          the mean of the embeddings of the real tokens, then a linear layer: one logit
    nearest(E, vocab, word, k)     the k tokens whose embeddings point the most nearly the same way as word's
"""
import collections
import re

import torch
from torch import nn

TOKEN = re.compile(r"[a-z]+|[0-9]+|[^\sa-z0-9]")
PAD, UNK = "<pad>", "<unk>"


def words(text):
    """Lower-case the text and return the list of matches of TOKEN: "Sugar, E322(i)" -> ['sugar', ',', 'e', '322',
    '(', 'i', ')']."""
    # TODO 10.1: Tokens: words, numbers and marks
    raise NotImplementedError("TODO 10.1")


class Vocab:
    """Vocab(counts, min_count): counts is a collections.Counter of tokens. self.itos = [PAD, UNK] followed by the
    tokens with count >= min_count, the most frequent first (ties in alphabetical order: sort by (-count, token));
    self.stoi maps each token to its position. encode(tokens) gives the ids (1 for an unknown token); decode(ids)
    the tokens; len(v) the size. build(token_lists, min_count) counts the tokens of all the lists."""
    # TODO 10.2: The vocabulary
    def __init__(self, counts, min_count=1):
        raise NotImplementedError("TODO 10.2")
    
    @classmethod
    def build(cls, token_lists, min_count=1):
        raise NotImplementedError("TODO 10.2")


def bpe_train(word_counts, n_merges):
    """Byte-pair encoding (Sennrich, Haddow and Birch, 2016). word_counts: a dict word -> count. Each word starts as
    the tuple of its characters followed by "</w>" (the end of a word). Repeat n_merges times: count every pair of
    neighbouring symbols over all words (weighted by the word's count); stop early if there is none; take the most
    frequent pair (ties: the smallest pair in Python's order, so take max over (count, reversed order) or sort);
    replace every occurrence of the pair, left to right, by the joined symbol; record the pair. Return the list of
    merges, each a pair of strings."""
    # TODO 10.3: Byte-pair encoding: learn the merges
    raise NotImplementedError("TODO 10.3")


def bpe_encode(word, merges):
    """Start from the characters of word and "</w>"; apply the merges in the order they were learnt, each to the
    whole word, left to right. Return the list of symbols."""
    # TODO 10.4: Byte-pair encoding: cut a word
    raise NotImplementedError("TODO 10.4")


def pad_batch(seqs, pad_id=0):
    """seqs: a list of lists of ids, of different lengths. Return (ids, lengths): ids a LongTensor B x T filled with
    pad_id, T the longest length, with each sequence copied to the start of its row; lengths a LongTensor of the
    lengths."""
    # TODO 10.5: Padding a batch
    raise NotImplementedError("TODO 10.5")


def mask_of(lengths, T):
    """B x T booleans, True at position t of row b when t < lengths[b]. One comparison with broadcasting:
    torch.arange(T) against lengths as a column."""
    # TODO 10.6: The mask of the real tokens
    raise NotImplementedError("TODO 10.6")


class BagOfEmbeddings(nn.Module):
    """self.emb = nn.Embedding(V, d, padding_idx=0); self.out = nn.Linear(d, 1). forward(ids, lengths): the
    embeddings (B x T x d); their mean over the real tokens only (multiply by the mask as floats, sum over T,
    divide by the lengths); the logit, as a flat vector of B."""
    # TODO 10.7: A bag of embeddings
    def __init__(self, V, d=64):
        super().__init__()
        raise NotImplementedError("TODO 10.7")


def nearest(E, vocab, word, k=5):
    """E: the V x d embedding matrix. The cosine similarity of word's row with every row (normalise the rows with
    torch.nn.functional.normalize, then one product); the k largest, leaving out the word itself and ids 0 and 1.
    Return [(token, similarity)] in decreasing order."""
    # TODO 10.8: Nearest neighbours in the embedding
    raise NotImplementedError("TODO 10.8")
