"""Tests of search.py (Lab 5). Run: make test (or python3 test_search.py)."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import torch  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import search as S  # noqa: E402

# 5.1
check_eq(S.analyse("Amul Taaza 500ml, E-322!"), ["amul", "taaza", "500", "ml", "e", "322"], "letters and digits")
check_eq(S.analyse(" ,. "), [], "no terms")

# 5.2
docs = ["sugar milk sugar", "salt", "milk powder milk milk", "rice flour"]
ix = S.Index(docs)
check_eq(ix.postings["sugar"], {0: 2}, "sugar twice in document 0")
check_eq(ix.postings["milk"], {0: 1, 2: 3}, "milk in documents 0 and 2")
check_eq(ix.length, [3, 1, 4, 2], "the lengths")
check(ix.N == 4 and ix.avgdl == 2.5, "N and the average length")

# 5.3
check(abs(S.bm25_idf(4, 1) - math.log(1 + 3.5 / 1.5)) < 1e-12, "idf of a rare term")
check(S.bm25_idf(4, 4) > 0, "a term in every document still has a small positive idf")

# 5.4
sc = S.bm25(ix, "milk", k1=1.2, b=0.75)
idf = math.log(1 + (4 - 2 + 0.5) / (2 + 0.5))
want0 = idf * 1 * 2.2 / (1 + 1.2 * (0.25 + 0.75 * 3 / 2.5))
want2 = idf * 3 * 2.2 / (3 + 1.2 * (0.25 + 0.75 * 4 / 2.5))
check(set(sc) == {0, 2} and abs(sc[0] - want0) < 1e-12 and abs(sc[2] - want2) < 1e-12, "BM25 by the formula")
check_eq(S.bm25(ix, "chocolate"), {}, "no document has the term")
two = S.bm25(ix, "milk milk")
check(abs(two[2] - 2 * want2) < 1e-12, "a term written twice in the query counts twice")
s0 = S.bm25(ix, "milk", b=0)
check(abs(s0[0] - idf * 2.2 / 2.2) < 1e-12, "b = 0: no length normalisation")

# 5.5
check_eq(S.top_k({3: 1.0, 1: 2.0, 2: 1.0}, 2), [(1, 2.0), (2, 1.0)], "best first, ties by document number")

# 5.6, 5.7
h = torch.tensor([[[1.0, 2.0], [3.0, 4.0], [100.0, 100.0]]])
check(torch.allclose(S.mean_pool(h, torch.tensor([[1, 1, 0]])), torch.tensor([[2.0, 3.0]])), "padding is left out")
from transformers import BertConfig, BertModel, PreTrainedTokenizerFast  # noqa: E402
from tokenizers import Tokenizer, models, pre_tokenizers  # noqa: E402

wl = Tokenizer(models.WordLevel({"[PAD]": 0, "[UNK]": 1, "milk": 2, "sugar": 3, "salt": 4}, unk_token="[UNK]"))
wl.pre_tokenizer = pre_tokenizers.Whitespace()
tok = PreTrainedTokenizerFast(tokenizer_object=wl, pad_token="[PAD]", unk_token="[UNK]")
torch.manual_seed(0)
bert = BertModel(BertConfig(vocab_size=5, hidden_size=8, num_hidden_layers=1, num_attention_heads=2,
                            intermediate_size=16, max_position_embeddings=16)).eval()
E = S.encode(bert, tok, ["milk sugar salt", "salt"], batch=1)
check(E.shape == (2, 8) and E.dtype == np.float32 and np.allclose(np.linalg.norm(E, axis=1), 1, atol=1e-6),
      "unit vectors, float32")
with torch.no_grad():
    e = bert(**tok(["salt"], return_tensors="pt")).last_hidden_state.mean(1)
check(np.allclose(E[1], (e / e.norm()).numpy()[0], atol=1e-6), "batch of 1: the plain mean of the tokens")
E2 = S.encode(bert, tok, ["milk sugar salt", "salt"], batch=2)
check(np.allclose(E, E2, atol=1e-5), "padding in a batch of 2 changes nothing")

# 5.8
D = np.array([[1, 0], [0, 1], [0.6, 0.8]], dtype=np.float32)
Q = np.array([[0, 1], [1, 0]], dtype=np.float32)
check_eq(S.dense_top_k(Q, D, 2).tolist(), [[1, 2], [0, 2]], "the two nearest of each query")

# 5.9 to 5.11
ranked = [5, 3, 9, 1]
check_eq(S.recall_at_k(ranked, {3, 1}, 2), 0.5, "one of two in the first two")
check_eq(S.recall_at_k(ranked, {3, 1}, 4), 1.0, "both in four")
check_eq(S.reciprocal_rank(ranked, {9}), 1 / 3, "first relevant at 3")
check_eq(S.reciprocal_rank(ranked, {7}), 0.0, "none")
check(abs(S.ndcg_at_k(ranked, {3, 1}, 4) - (1 / math.log2(3) + 1 / math.log2(5)) / (1 + 1 / math.log2(3))) < 1e-12,
      "nDCG at 4")
check_eq(S.ndcg_at_k([1, 3], {3, 1}, 2), 1.0, "the best list scores 1")

# 5.12
check_eq(S.rrf([[1, 2, 3], [3, 1, 4]], k=60), [1, 3, 2, 4], "1 is first and second; 3 is third and first")
check_eq(S.rrf([[7], [8]], k=60), [7, 8], "a tie: the smaller first")

report("test_search")
