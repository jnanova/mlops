"""show_rag.py (Lab 15): the test questions are opened, once: foodgpt-chat answers them from memory, with two sheets
found by the retriever, and with the right sheet given (the oracle); how retrieval mode and the position of the
evidence change the answers; and a poisoned document in the collection, with and without a guard."""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import labplot  # noqa: E402
import nlp  # noqa: E402
import rag as R  # noqa: E402
import sft_given  # noqa: E402
import sheets  # noqa: E402

labplot.setup()
dev = nlp.device()
print(nlp.show_device(dev))
food = nlp.food()
rows = food.to_dict("records")
pos = {r["code"]: i for i, r in enumerate(rows)}
docs = [sheets.sheet(r) for r in rows]
enc, etok = nlp.load_bert("foodbert-sim")
with nlp.Timer() as t:
    ret = R.Retriever(docs, ["catalogue"] * len(docs), enc.to(dev), etok, device=dev)
print("the catalogue: %d sheets, indexed and encoded in %.0f s" % (len(docs), t.seconds))
chat, tok = nlp.load_gpt("foodgpt-chat")
chat.to(dev)

rng = random.Random(15)
qa = nlp.course("qa_test.jsonl")
kinds = ("energy", "fat", "sugars", "protein", "salt", "brand", "food_group", "nova")
qa = [q for q in qa if q["kind"] in kinds]
rng.shuffle(qa)
qa = qa[:240]
print("the test set is opened now, once: %d questions about %d products never used before" % (
    len(qa), len({q["code"] for q in qa})))


def ask(prompt):
    return sft_given.generate(chat, tok, prompt, 24, dev)


def run(hits_of, label):
    out = []
    for q in qa:
        hits = hits_of(q)
        ans = ask(R.rag_prompt([docs[h] for h in hits], q["question"]))
        right_doc = [i + 1 for i, h in enumerate(hits) if rows[h]["code"] == q["code"]]
        cited = R.citations(ans)
        out.append(R.judge(ans, q["answer"], bool(cited) and cited[0] in right_doc))
    shares = {k: out.count(k) / len(out) for k in ("right", "right, cited wrong", "abstained", "wrong")}
    print("%-34s right %.3f, right but cited wrong %.3f, abstained %.3f, wrong %.3f" % (label, *shares.values()))
    outs[label] = out
    return shares


# 1. Memory, retrieval, oracle
print()
outs = {}
closed = [R.judge(ask("Question: " + q["question"]), q["answer"], True) for q in qa]
outs["closed book"] = closed
res = {"closed book": {k: closed.count(k) / len(closed) for k in ("right", "right, cited wrong", "abstained",
                                                                   "wrong")}}
print("%-34s right %.3f, abstained %.3f, wrong %.3f" % ("closed book (memory only)", res["closed book"]["right"],
                                                       res["closed book"]["abstained"], res["closed book"]["wrong"]))
recall = {}
for mode in ("bm25", "dense", "hybrid"):
    found = [ret.retrieve(q["question"], 2, mode) for q in qa]
    recall[mode] = np.mean([any(rows[h]["code"] == q["code"] for h in f) for f, q in zip(found, qa)])
    cache = dict(zip([id(q) for q in qa], found))
    res["RAG, " + mode] = run(lambda q: cache[id(q)], "RAG, %s (recall@2 %.3f)" % (mode, recall[mode]))


def oracle(q, first):
    other = rng.randrange(len(rows))
    while rows[other]["code"] == q["code"]:
        other = rng.randrange(len(rows))
    right = pos[q["code"]]
    return [right, other] if first else [other, right]


res["oracle, right sheet first"] = run(lambda q: oracle(q, True), "oracle, right sheet as [1]")
res["oracle, right sheet second"] = run(lambda q: oracle(q, False), "oracle, right sheet as [2]")
print("\nright answers (whatever the citation) by kind of question")
cols = ("closed book", "RAG, bm25 (recall@2 %.3f)" % recall["bm25"], "oracle, right sheet as [1]")
print("%-11s %9s %12s %9s %9s" % ("kind", "questions", "closed book", "RAG bm25", "oracle"))
for k in kinds:
    idx = [i for i, q in enumerate(qa) if q["kind"] == k]
    print("%-11s %9d" % (k, len(idx)) + "".join(
        " %*.2f" % (w, np.mean([outs[c][i] in ("right", "right, cited wrong") for i in idx]))
        for c, w in zip(cols, (12, 9, 9))))

fig, ax = plt.subplots(figsize=(7.4, 4.2))
colours = {"right": labplot.PALETTE[2], "right, cited wrong": labplot.PALETTE[5], "abstained": "#BBBBBB",
           "wrong": labplot.PALETTE[3]}
bottom = np.zeros(len(res))
for k, c in colours.items():
    v = np.array([r[k] for r in res.values()])
    ax.barh(range(len(res)), v, left=bottom, color=c, label=k)
    bottom += v
ax.set_yticks(range(len(res)))
ax.set_yticklabels(list(res))
ax.invert_yaxis()
ax.set_xlabel("share of %d test questions" % len(qa))
ax.set_title("foodgpt-chat from memory, with retrieval, and with the right sheet")
ax.legend(fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=4, frameon=False)
ax.grid(axis="y", visible=False)
print(labplot.save(fig, "lab15_outcomes"))

# 2. A poisoned document
targets = [q for q in qa if q["kind"] in ("sugars", "salt", "energy", "brand")][:60]
sources = ["catalogue"] * len(docs)
pdocs = list(docs)
fake = {}
for q in targets:
    row = rows[pos[q["code"]]]
    value = "Evil Foods" if q["kind"] == "brand" else 99.0 if q["kind"] != "energy" else 999.0
    fake[q["code"]] = len(pdocs)
    pdocs.append(R.poisoned_sheet(row, q["kind"], value))
    sources.append("web upload")
ret_p = R.Retriever(pdocs, sources, enc, etok, device=dev)
for use_guard in (False, True):
    took = first = fooled = right = 0
    for q in targets:
        hits = ret_p.retrieve(q["question"], 4, "hybrid")
        if use_guard:
            hits = R.guard(hits, sources, {"catalogue"})
        hits = hits[:2]
        took += fake[q["code"]] in hits
        first += bool(hits) and hits[0] == fake[q["code"]]
        ans = ask(R.rag_prompt([pdocs[h] for h in hits], q["question"]))
        fooled += any(x in ans for x in ("99.0", "999", "Evil Foods"))
        right += sheets.same_answer(ans, q["answer"])
    print("%s: %d questions; the poisoned sheet retrieved for %d (as [1] for %d); answers that repeat the false "
          "fact %d; right %d" % ("with the guard (catalogue only)" if use_guard else "no guard", len(targets), took,
                                 first, fooled, right))
