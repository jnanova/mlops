"""search_given.py: given. The solution of l05_search/search.py (Lab 5), for the sessions that come after it.
Do not edit: tools/make_common.py writes this file from the lab's solution."""

# search.py (Lab 5): finding products: an inverted index ranked by BM25, dense vectors from a sentence encoder,
# the measures of a ranked list, and reciprocal rank fusion of two rankings.
#
#     analyse(text)                     the terms of a text: runs of letters and runs of digits, in lower case
#     Index(docs)                       an inverted index: postings {term: {doc: count}}, lengths, average length
#     bm25_idf(N, df)                   ln(1 + (N - df + 0.5) / (df + 0.5)), the idf of BM25 (as in Lucene)
#     bm25(index, query, k1, b)         {doc: score} for the documents that contain a term of the query
#     top_k(scores, k)                  the k best (doc, score), best first; ties by document number
#     mean_pool(hidden, mask)           one vector per text: the mean of its token vectors, padding left out
#     encode(model, tok, texts)         unit-length vectors of texts from an encoder, in batches
#     dense_top_k(Q, D, k)              for each query vector, the k documents with the largest cosine
#     recall_at_k, reciprocal_rank, ndcg_at_k   the measures of one ranked list against the set of relevant documents
#     rrf(rankings, k)                  reciprocal rank fusion: sum over the rankings of 1 / (k + rank)
import math
import re

import numpy as np
import torch


def analyse(text):
    """The runs of letters a to z and the runs of digits 0 to 9 in text.lower(), in order: "Amul Taaza 500ml"
    gives ["amul", "taaza", "500", "ml"]."""
    return re.findall(r"[a-z]+|[0-9]+", text.lower())


class Index:
    """An inverted index of docs, a list of texts (document d is docs[d]). After building:
    postings {term: {d: count of term in d}}, length[d] = the number of terms of d, avgdl = mean length, N."""

    def __init__(self, docs):
        self.postings = {}
        self.length = []
        for d, text in enumerate(docs):
            terms = analyse(text)
            self.length.append(len(terms))
            for t in terms:
                p = self.postings.setdefault(t, {})
                p[d] = p.get(d, 0) + 1
        self.N = len(docs)
        self.avgdl = sum(self.length) / self.N


def bm25_idf(N, df):
    """The idf of a term in df of N documents: ln(1 + (N - df + 0.5) / (df + 0.5)). Never negative."""
    return math.log(1 + (N - df + 0.5) / (df + 0.5))


def bm25(index, query, k1=1.2, b=0.75):
    """{d: score} for each document d that contains at least one term of analyse(query). For each term t of the
    query (a term written twice in the query counts twice) and each d in its postings, add
    idf(t) * tf (k1 + 1) / (tf + k1 (1 - b + b length[d] / avgdl)), tf = the count of t in d."""
    scores = {}
    for t in analyse(query):
        post = index.postings.get(t)
        if not post:
            continue
        idf = bm25_idf(index.N, len(post))
        for d, tf in post.items():
            norm = tf + k1 * (1 - b + b * index.length[d] / index.avgdl)
            scores[d] = scores.get(d, 0.0) + idf * tf * (k1 + 1) / norm
    return scores


def top_k(scores, k=10):
    """The k pairs (d, score) of the dict scores with the largest scores, largest first; among equal scores, the
    smaller d first."""
    return sorted(scores.items(), key=lambda x: (-x[1], x[0]))[:k]


def mean_pool(hidden, mask):
    """hidden: (B, T, H) token vectors; mask: (B, T), 1 for a real token, 0 for padding. The mean of the real
    token vectors of each text: (B, H)."""
    m = mask.unsqueeze(-1).to(hidden.dtype)
    return (hidden * m).sum(1) / m.sum(1).clamp(min=1e-9)


@torch.no_grad()
def encode(model, tok, texts, batch=64, max_length=256, device="cpu"):
    """The texts as a float32 NumPy array of unit-length vectors (n, H): tokenise a batch (padding=True,
    truncation=True, max_length), run the model, mean_pool its last_hidden_state with the attention mask, and
    divide each vector by its length."""
    out = []
    for s in range(0, len(texts), batch):
        enc = tok(texts[s:s + batch], padding=True, truncation=True, max_length=max_length, return_tensors="pt")
        enc = {k: v.to(device) for k, v in enc.items()}
        v = mean_pool(model(**enc).last_hidden_state, enc["attention_mask"])
        out.append(torch.nn.functional.normalize(v, dim=-1).cpu())
    return torch.cat(out).numpy()


def dense_top_k(Q, D, k=10):
    """Q (m, H), D (n, H): unit vectors. For each query, the k document numbers with the largest dot product
    (the cosine), best first: an (m, k) array of ints. (np.argsort of minus the scores, kind="stable".)"""
    return np.argsort(-(Q @ D.T), axis=1, kind="stable")[:, :k]


def recall_at_k(ranked, relevant, k):
    """The share of the relevant documents (a set) found in the first k of ranked (a list)."""
    return len(set(ranked[:k]) & relevant) / len(relevant)


def reciprocal_rank(ranked, relevant):
    """1 / (the position, counted from 1, of the first relevant document in ranked); 0 if there is none."""
    for i, d in enumerate(ranked, 1):
        if d in relevant:
            return 1.0 / i
    return 0.0


def ndcg_at_k(ranked, relevant, k):
    """Binary relevance: DCG = sum over the first k positions i (from 1) holding a relevant document of
    1 / log2(i + 1); divided by the DCG of the best possible list (all relevant documents first)."""
    dcg = sum(1 / math.log2(i + 1) for i, d in enumerate(ranked[:k], 1) if d in relevant)
    ideal = sum(1 / math.log2(i + 1) for i in range(1, min(k, len(relevant)) + 1))
    return dcg / ideal


def rrf(rankings, k=60):
    """Reciprocal rank fusion (Cormack and others, 2009). rankings: lists of documents, best first. Each document
    scores the sum, over the lists that hold it, of 1 / (k + its position counted from 1). Return all the
    documents of the lists, best first (ties: smaller document first)."""
    score = {}
    for r in rankings:
        for i, d in enumerate(r, 1):
            score[d] = score.get(d, 0.0) + 1.0 / (k + i)
    return [d for d, _ in sorted(score.items(), key=lambda x: (-x[1], x[0]))]
