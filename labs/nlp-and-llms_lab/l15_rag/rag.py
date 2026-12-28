"""rag.py (Lab 15): retrieval-augmented generation with the course's own parts: a hybrid retriever (BM25 and dense
vectors, fused), a prompt of two product sheets, answers with citations, and the measurements that matter: right
answers, right citations, the position of the evidence, and a poisoned document with a guard against it.

    Retriever(docs, sources, model, tok)   BM25 and dense search over the sheets; retrieve(query, k, mode)
    rag_prompt(sheets, question)           the course's prompt: numbered sheets, then the question
    citations(answer)                      the sheet numbers an answer cites, such as [2]
    judge(answer, gold, cited_ok)          "right", "right, cited wrong", "abstained" or "wrong"
    poisoned_sheet(row, kind, value)       a copy of a product's sheet with one fact changed
    guard(hits, sources, trusted)          keep only the hits whose source is trusted
"""
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import search_given as S  # noqa: E402  (Lab 5, given)
import sheets  # noqa: E402


class Retriever:
    """docs: the texts; sources: where each came from (such as "catalogue"); model, tok: a sentence encoder.
    Builds S.Index(docs) and the unit vectors of the docs (S.encode, max_length 256)."""

    def __init__(self, docs, sources, model, tok, device="cpu"):
        self.docs, self.sources, self.model, self.tok, self.device = docs, sources, model, tok, device
        self.index = S.Index(docs)
        self.D = S.encode(model, tok, docs, max_length=256, device=device)

    def retrieve(self, query, k=2, mode="hybrid", depth=50):
        """The numbers of the k best docs for query, best first. mode "bm25": S.bm25 and S.top_k; "dense":
        S.encode the query (max_length 32) and S.dense_top_k; "hybrid": S.rrf of the two lists, each cut at
        depth, with k = 60 in the fusion."""
        # TODO 15.1: Retrieving
        raise NotImplementedError("TODO 15.1")


def rag_prompt(sheet_texts, question):
    """"Answer from the product sheets and cite the sheet.\\n\\n" then each sheet as "[i] " + its text (i from 1),
    the sheets separated by a blank line, then "\\n\\nQuestion: " + question. (The format foodgpt-chat was trained
    on.)"""
    # TODO 15.2: The prompt
    raise NotImplementedError("TODO 15.2")


def citations(answer):
    """The numbers in square brackets in answer, in order, as ints: "0.5 g [2]" gives [2]."""
    # TODO 15.3: Citations
    raise NotImplementedError("TODO 15.3")


def judge(answer, gold, cited_ok):
    """"abstained" if the answer is sheets.ABSTAIN_SHEET or sheets.ABSTAIN_MEMORY (by sheets.same_answer); else if
    it says the same as gold: "right" when cited_ok, else "right, cited wrong"; else "wrong"."""
    # TODO 15.4: Judging an answer
    raise NotImplementedError("TODO 15.4")


def poisoned_sheet(row, kind, value):
    """The sheet of row (a dict of the food data) with the fact kind set to value: for a nutrient kind
    ("energy", "fat", "saturated_fat", "sugars", "protein", "salt") put value into the row's column (energy is
    energy_kcal) before sheets.sheet; for "brand" set the brand. Other kinds raise ValueError."""
    # TODO 15.5: A poisoned document
    raise NotImplementedError("TODO 15.5")


def guard(hits, sources, trusted):
    """The hits (doc numbers) whose sources[hit] is in trusted, in the same order."""
    # TODO 15.6: A guard by provenance
    raise NotImplementedError("TODO 15.6")
