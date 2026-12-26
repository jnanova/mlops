"""Tests of tokens.py (Lab 10). Run: make test (or python3 test_tokens.py)."""
import collections
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
from torch import nn  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import tokens as K  # noqa: E402

# 10.1
check_eq(K.words("Sugar, E322(i), Palm-Oil 2.5%"),
         ["sugar", ",", "e", "322", "(", "i", ")", ",", "palm", "-", "oil", "2", ".", "5", "%"], "the tokens of a list")
check_eq(K.words("  "), [], "no tokens in spaces")

# 10.2
v = K.Vocab.build([["salt", "sugar", "salt"], ["sugar", "oil", "salt", "milk"]], min_count=2)
check_eq(v.itos, ["<pad>", "<unk>", "salt", "sugar"], "pad, unk, then by count; rare tokens left out")
check_eq(v.encode(["sugar", "oil", "salt"]), [3, 1, 2], "an unknown token is 1")
check_eq(v.decode([2, 3, 0]), ["salt", "sugar", "<pad>"], "decode")
v2 = K.Vocab(collections.Counter({"b": 2, "a": 2, "c": 5}))
check_eq(v2.itos[2:], ["c", "a", "b"], "ties in alphabetical order")
check_eq(len(v2), 5, "len")

# 10.3, 10.4: the example of Sennrich and others
wc = {"low": 5, "lower": 2, "newest": 6, "widest": 3}
m = K.bpe_train(wc, 4)
check_eq(m, [("e", "s"), ("es", "t"), ("est", "</w>"), ("l", "o")], "the first four merges")
check_eq(K.bpe_encode("lowest", m), ["lo", "w", "est</w>"], "lowest, never seen, is cut into known pieces")
check_eq(K.bpe_encode("newest", K.bpe_train(wc, 100)), ["newest</w>"], "with enough merges, a frequent word is one symbol")
check_eq(len(K.bpe_train({"ab": 1}, 10)), 2, "it stops when nothing is left to merge")

# 10.5, 10.6
ids, lengths = K.pad_batch([[5, 6, 7], [8], [9, 10]])
check(torch.equal(ids, torch.tensor([[5, 6, 7], [8, 0, 0], [9, 10, 0]])) and lengths.tolist() == [3, 1, 2],
      "padded with 0, lengths kept")
check(torch.equal(K.mask_of(lengths, 3), torch.tensor([[True, True, True], [True, False, False],
                                                       [True, True, False]])), "the mask")

# 10.7
torch.manual_seed(0)
b = K.BagOfEmbeddings(12, 4)
check(b.emb.padding_idx == 0 and torch.equal(b.emb.weight[0], torch.zeros(4)), "the padding row is 0")
out = b(ids, lengths)
check(out.shape == (3,), "one logit per list")
ids2, l2 = K.pad_batch([[5, 6, 7], [8, 3, 3, 3, 3, 3], [9, 10]])
ids2[1, 1:] = 0
l2 = torch.tensor([3, 1, 2])
check(torch.allclose(b(ids2, l2), out, atol=1e-6), "more padding changes nothing")
bag = nn.EmbeddingBag(12, 4, mode="mean")
bag.weight.data.copy_(b.emb.weight.data)
flat = torch.tensor([5, 6, 7, 8, 9, 10])
check(torch.allclose(b.out(bag(flat, torch.tensor([0, 3, 4]))).reshape(-1), out, atol=1e-6),
      "the same as nn.EmbeddingBag(mode='mean')")

# 10.8
voc = K.Vocab(collections.Counter({"a": 3, "b": 2, "c": 1}))
E = torch.tensor([[0.0, 0], [0, 0], [1, 0], [1, 0.1], [-1, 0]])
nb = K.nearest(E, voc, "a", 2)
check_eq([t for t, _ in nb], ["b", "c"], "b points the same way as a; c the opposite")
check(abs(nb[1][1] + 1) < 1e-6, "cosine -1 for the opposite direction")
report("test_tokens")
