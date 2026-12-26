"""Tests of contrastive.py (Lab 6). Run: make test (or python3 test_contrastive.py)."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import contrastive as K  # noqa: E402

# 6.1
torch.manual_seed(0)
q = F.normalize(torch.randn(4, 8), dim=-1)
d = F.normalize(torch.randn(4, 8), dim=-1)
want = -torch.log_softmax(q @ d.T / 0.1, dim=1).diagonal().mean()
check(torch.allclose(K.info_nce(q, d, 0.1), want), "InfoNCE by the formula")
check(K.info_nce(q, q, 0.01) < 0.05, "documents equal to their queries: the loss is near 0")
same = F.normalize(torch.ones(4, 8), dim=-1)
check(abs(K.info_nce(same, same, 0.05).item() - math.log(4)) < 1e-5, "all alike: log B")

# 6.2: a tiny encoder learns to match each word to its own sentence
from transformers import BertConfig, BertModel, PreTrainedTokenizerFast  # noqa: E402
from tokenizers import Tokenizer, models, pre_tokenizers  # noqa: E402

words = ["milk", "salt", "rice", "tea", "oil", "jam", "egg", "nut"]
v = {"[PAD]": 0, "[UNK]": 1, "the": 2, "is": 3, "here": 4}
v.update({w: i + 5 for i, w in enumerate(words)})
wl = Tokenizer(models.WordLevel(v, unk_token="[UNK]"))
wl.pre_tokenizer = pre_tokenizers.Whitespace()
tok = PreTrainedTokenizerFast(tokenizer_object=wl, pad_token="[PAD]", unk_token="[UNK]")
torch.manual_seed(0)
bert = BertModel(BertConfig(vocab_size=len(v), hidden_size=16, num_hidden_layers=1, num_attention_heads=2,
                            intermediate_size=32, max_position_embeddings=300))
pairs = [(w, "the %s is here" % w) for w in words]
losses = K.train_encoder(bert, tok, pairs, steps=60, batch=8, tau=0.1, lr=3e-3, log=None)
check(len(losses) == 60 and np.mean(losses[-10:]) < 0.5 * np.mean(losses[:10]), "the loss falls")
check(not bert.training, "left in evaluation mode")
with torch.no_grad():
    Q = K.embed(bert, tok, words, 32)
    D = K.embed(bert, tok, [p[1] for p in pairs], 256)
check(((Q @ D.T).argmax(1) == torch.arange(8)).float().mean() >= 0.75, "most words now find their own sentence")

# 6.3
rng = np.random.default_rng(1)
centres_true = np.eye(3, 5)
X = np.vstack([c + 0.05 * rng.normal(size=(40, 5)) for c in centres_true])
X = X / np.linalg.norm(X, axis=1, keepdims=True)
C, a = K.kmeans(X, 3, iters=10, seed=0)
check_eq(C.shape, (3, 5), "three centres")
check(np.allclose(np.linalg.norm(C, axis=1), 1), "of unit length")
check(all(len(set(a[i * 40:(i + 1) * 40])) == 1 for i in range(3)) and len(set(a)) == 3, "the three clouds found")
check(np.array_equal(K.kmeans(X, 3, seed=0)[1], K.kmeans(X, 3, seed=0)[1]), "the same seed, the same answer")

# 6.4, 6.5, 6.6
ivf = K.IVF(X, C)
check_eq(sum(len(x) for x in ivf.lists), 120, "every document in one list")
check(all(np.all(np.diff(x) > 0) for x in ivf.lists), "lists in increasing order")
Qv = X[[0, 50, 100]]
exact = np.argsort(-(Qv @ X.T), axis=1, kind="stable")[:, :5].tolist()
check_eq(K.ivf_search(ivf, Qv, k=5, nprobe=3), exact, "all the lists: the exact answer")
one = K.ivf_search(ivf, Qv, k=5, nprobe=1)
check(all(len(r) == 5 for r in one), "one list is enough here")
check_eq(K.overlap_at_k([[1, 2, 3]], [[3, 4, 5]], 3), 1 / 3, "one in three")
check_eq(K.overlap_at_k(exact, exact, 5), 1.0, "all")

report("test_contrastive")
