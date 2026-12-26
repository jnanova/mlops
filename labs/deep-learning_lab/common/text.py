"""text.py: the ingredient lists as sequences of tokens, given from Lab 11 on (you write words, the vocabulary and
pad_batch yourself in Lab 10, steps 10.1, 10.2 and 10.5).

    words(text)                   the tokens of a list: runs of letters, runs of digits, and each other visible
                                  character on its own ("sugar, e322(i)" -> sugar , e 322 ( i ))
    Vocab(counts, min_count)      token <-> id; id 0 is <pad>, id 1 is <unk>; tokens seen fewer than min_count times
                                  become <unk>. Vocab.build(lists_of_tokens, min_count); v.encode(tokens);
                                  v.decode(ids); len(v); v.itos (the list of tokens); v.stoi (the dict)
    pad_batch(seqs, pad_id=0)     (ids, lengths): a LongTensor B x T padded with pad_id, T the longest length, and
                                  the LongTensor of lengths
    nova_sets(max_len=200, min_count=3)
                                  (vocab, {"train": ..., "val": ...}): the products with a list and a NOVA group, as
                                  lists of token ids (cut to max_len) with the label 1 for NOVA 4; the vocabulary
                                  is built from the training lists only. The test set is left out: open it with
                                  nova_test(vocab, max_len), once, at the end of Lab 14
    loader(items, batch, shuffle, seed)  a DataLoader whose batches are (ids, lengths, labels)
"""
import collections
import os
import re
import sys

import torch
from torch.utils.data import DataLoader

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dl  # noqa: E402

TOKEN = re.compile(r"[a-z]+|[0-9]+|[^\sa-z0-9]")
PAD, UNK = "<pad>", "<unk>"


def words(text):
    return TOKEN.findall(text.lower())


class Vocab:
    def __init__(self, counts, min_count=1):
        keep = sorted((t for t, c in counts.items() if c >= min_count), key=lambda t: (-counts[t], t))
        self.itos = [PAD, UNK] + keep
        self.stoi = {t: i for i, t in enumerate(self.itos)}

    @classmethod
    def build(cls, token_lists, min_count=1):
        return cls(collections.Counter(t for toks in token_lists for t in toks), min_count)

    def __len__(self):
        return len(self.itos)

    def encode(self, tokens):
        return [self.stoi.get(t, 1) for t in tokens]

    def decode(self, ids):
        return [self.itos[i] for i in ids]


def pad_batch(seqs, pad_id=0):
    lengths = torch.tensor([len(s) for s in seqs], dtype=torch.long)
    out = torch.full((len(seqs), int(lengths.max())), pad_id, dtype=torch.long)
    for i, s in enumerate(seqs):
        out[i, :len(s)] = torch.as_tensor(s, dtype=torch.long)
    return out, lengths


def _items(df, vocab, max_len):
    d = df[df["ingredients"].notna() & df["nova_group"].notna()]
    return [(vocab.encode(words(t))[:max_len] or [1], float(g == 4))
            for t, g in zip(d["ingredients"], d["nova_group"])]


def nova_sets(max_len=200, min_count=3):
    df = dl.food()
    tr = dl.food_split(df, "train")
    tr = tr[tr["ingredients"].notna() & tr["nova_group"].notna()]
    vocab = Vocab.build([words(t) for t in tr["ingredients"]], min_count)
    return vocab, {s: _items(dl.food_split(df, s), vocab, max_len) for s in ("train", "val")}


def nova_test(vocab, max_len=200):
    return _items(dl.food_split(dl.food(), "test"), vocab, max_len)


def _collate(batch):
    ids, lengths = pad_batch([b[0] for b in batch])
    return ids, lengths, torch.tensor([b[1] for b in batch])


def loader(items, batch=64, shuffle=False, seed=0):
    g = torch.Generator().manual_seed(seed)
    return DataLoader(items, batch_size=batch, shuffle=shuffle, generator=g, collate_fn=_collate)
