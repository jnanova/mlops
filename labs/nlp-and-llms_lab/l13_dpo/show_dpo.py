"""show_dpo.py (Lab 13): foodgpt-chat answers closed-book questions (no sheet) about products it read in pretraining
and about products it never saw. First, DPO on the course's ready-made preference pairs; then pairs made from the
model's own answers, a short supervised step on their preferred answers, and DPO from there. We count the right
answers, the abstentions ("I do not know.") and the confident wrong answers of each model, by kind of question."""
import copy
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import torch  # noqa: E402

import dpo as D  # noqa: E402
import labplot  # noqa: E402
import nlp  # noqa: E402
import sft_given  # noqa: E402
import sheets  # noqa: E402

labplot.setup()
dev = nlp.device()
print(nlp.show_device(dev))
KINDS = ("brand", "food_group", "energy")
TARGETS = ("q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj")
IDK = sheets.ABSTAIN_MEMORY
food = nlp.food()
rng = random.Random(0)


def questions(df, per_kind, seed):
    """Closed-book questions about the products of df, per_kind of each kind: (question, answer, kind, code)."""
    out = {k: [] for k in KINDS}
    for r in df.sample(frac=1, random_state=seed).to_dict("records"):
        if all(len(v) >= per_kind for v in out.values()):
            break
        ks = [k for k in KINDS if sheets.fact(r, k) is not None and len(out[k]) < per_kind]
        if ks:
            k = rng.choice(ks)
            out[k].append(("Question: " + sheets.question(r, k, rng.randrange(3)), sheets.fact(r, k), k, r["code"]))
    return [x for k in KINDS for x in out[k]]


train = nlp.food_split(food, "train")
seen_q = questions(train, 50, 1)                                   # products read in pretraining
unseen_q = questions(nlp.food_split(food, "val_b"), 50, 1)          # products never shown to any model
print("closed-book questions to evaluate on: %d about products seen in pretraining, %d about products never seen "
      "(50 of each kind: %s)" % (len(seen_q), len(unseen_q), ", ".join(KINDS)))

chat, tok = nlp.load_gpt("foodgpt-chat")
chat.to(dev)


def rates(model):
    res = {}
    for part, qs in (("seen", seen_q), ("never seen", unseen_q)):
        out = [(k, D.outcome(sft_given.generate(model, tok, q, 24, dev), a)) for q, a, k, _ in qs]
        res[part] = {k: {o: sum(1 for kk, oo in out if kk == k and oo == o) / 50 for o in ("right", "abstained",
                                                                                       "wrong")} for k in KINDS}
    return res


def with_lora(model):
    m = copy.deepcopy(model)
    sft_given.add_lora(m, TARGETS, r=16, alpha=32)
    return m


def held_out_ranked(policy, ref, held, beta):
    P = [h["prompt"] for h in held]
    lp = [D.seq_logprob(m, tok, P, [h[w] for h in held]) for m in (policy, ref) for w in ("chosen", "rejected")]
    return float((D.dpo_loss(*lp, beta)[1] > 0).float().mean())


results = {"foodgpt-chat": rates(chat)}

# 1. DPO on ready-made pairs: the true answer over a wrong one for products seen in pretraining, and "I do not
#    know." over a guess for products never shown
pairs = nlp.course("prefs_train.jsonl")
rng.shuffle(pairs)
print("\n1. Ready-made pairs: %d (%d about products seen, chosen = the true answer; %d about products never shown, "
      "chosen = %r)" % (len(pairs), sum(p["known"] for p in pairs), sum(not p["known"] for p in pairs), IDK))
print("   an example: %s" % {k: pairs[0][k] for k in ("prompt", "chosen", "rejected")})
with torch.no_grad():
    probe = [p for p in pairs if not p["known"]][:40]
    lp_idk = D.seq_logprob(chat, tok, [p["prompt"] for p in probe], [IDK] * 40)
    own = [sft_given.generate(chat, tok, p["prompt"], 24, dev) for p in probe]
    lp_own = D.seq_logprob(chat, tok, [p["prompt"] for p in probe], own)
print("   foodgpt-chat, on 40 of these questions: log P(%r) %.1f on average; log P(its own answer) %.1f" % (
    IDK, float(lp_idk.mean()), float(lp_own.mean())))
nlp.seed(0)                                         # before the adapters: their matrices A are drawn at random
policy = with_lora(chat)
with nlp.Timer() as t:
    D.train_dpo(policy, chat, tok, pairs[200:], steps=300, batch=8, beta=0.1, lr=5e-4, log=None)
print("   DPO, beta 0.1, 300 steps of 8 pairs in %.0f s: held-out pairs ranked right %.3f" % (
    t.seconds, held_out_ranked(policy, chat, pairs[:200], 0.1)))
with torch.no_grad():                               # where the margin came from: the log probabilities themselves
    for known, what in ((True, "the true answer over a wrong one"), (False, "%r over a guess" % IDK)):
        h = [p for p in pairs[:200] if p["known"] == known]
        lp = [float(D.seq_logprob(m, tok, [p["prompt"] for p in h], [p[w] for p in h]).mean())
              for w in ("chosen", "rejected") for m in (chat, policy)]
        print("   held-out pairs preferring %s (%d): mean log P(chosen) %.1f -> %.1f, log P(rejected) %.1f -> %.1f"
              % (what, len(h), *lp))
fg = [q for q, _, k, _ in seen_q if k == "food_group"][:3]
print("   three answers after DPO:", "; ".join(
    "%r -> %r" % (q[len("Question: "):], sft_given.generate(policy, tok, q, 24, dev)) for q in fg))
results["DPO on ready-made pairs"] = rates(policy)

# 2. Pairs from the model's own answers
pool = questions(train[~train["code"].isin({x[3] for x in seen_q})], 450, 2) + questions(
    nlp.food_split(food, "val_a"), 150, 2)
with nlp.Timer() as t:
    answers = [sft_given.generate(chat, tok, q, 24, dev) for q, _, _, _ in pool]
own_pairs = []
for (q, a, k, _), got in zip(pool, answers):
    if sheets.same_answer(got, a):
        own_pairs.append({"prompt": q, "chosen": a, "rejected": IDK, "kind": k})
    else:
        own_pairs.append({"prompt": q, "chosen": IDK, "rejected": got, "kind": k})
rng.shuffle(own_pairs)
print("\n2. Pairs from foodgpt-chat's own answers to %d questions (answered in %.0f s): right -> (answer, %r); "
      "wrong -> (%r, its answer)" % (len(pool), t.seconds, IDK, IDK))
for k in KINDS:
    v = [p["chosen"] != IDK for p in own_pairs if p["kind"] == k]
    print("   %-11s it was right on %3d of %d" % (k, sum(v), len(v)))
held, own_train = own_pairs[:200], own_pairs[200:]
nlp.seed(0)
sftm = with_lora(chat)
with nlp.Timer() as t:
    sft_given.train_sft(sftm, tok, [sft_given.sft_example(tok, p["prompt"], p["chosen"]) for p in own_train], steps=150,
                     batch=8, lr=1e-3, device=dev, log=None)
print("   supervised step on the chosen answers: 150 steps of 8 in %.0f s" % t.seconds)
results["SFT on own pairs"] = rates(sftm)
ref = copy.deepcopy(sftm)
policy = copy.deepcopy(sftm)
nlp.seed(0)
with nlp.Timer() as t:
    D.train_dpo(policy, ref, tok, own_train, steps=300, batch=8, beta=0.1, lr=5e-4, log=None)
print("   then DPO, beta 0.1, 300 steps of 8 pairs in %.0f s, with the supervised model as the reference: held-out "
      "pairs ranked right %.3f" % (t.seconds, held_out_ranked(policy, ref, held, 0.1)))
results["SFT, then DPO"] = rates(policy)

print("\n%-24s %-11s %-11s %7s %10s %7s" % ("", "products", "question", "right", "abstained", "wrong"))
for name, r in results.items():
    for part in ("seen", "never seen"):
        for k in KINDS:
            v = r[part][k]
            print("%-24s %-11s %-11s %7.2f %10.2f %7.2f" % (name, part, k, v["right"], v["abstained"], v["wrong"]))
    tot = {o: np.mean([r[p][k][o] for p in r for k in KINDS]) for o in ("right", "abstained", "wrong")}
    print("%-24s %-11s %-11s %7.3f %10.3f %7.3f" % (name, "all", "all", tot["right"], tot["abstained"],
                                                    tot["wrong"]))

fig, axs = plt.subplots(1, 3, figsize=(10.5, 3.8), sharey=True)
colours = {"right": labplot.PALETTE[2], "abstained": "#BBBBBB", "wrong": labplot.PALETTE[3]}
names = list(results)
short = ["chat", "DPO,\nready-made", "SFT,\nown pairs", "SFT,\nthen DPO"]
for ax, k in zip(axs, KINDS):
    bottom = np.zeros(len(names))
    for o, c in colours.items():
        v = np.array([np.mean([results[n][p][k][o] for p in ("seen", "never seen")]) for n in names])
        ax.bar(range(len(names)), v, bottom=bottom, color=c, label=o)
        bottom += v
    ax.set_xticks(range(len(names)))
    ax.set_xticklabels(short, fontsize=8)
    ax.set_title({"brand": "questions about the brand", "food_group": "questions about the food group",
                  "energy": "questions about the energy value"}[k], fontsize=10)
    ax.set_ylim(0, 1.2)
    ax.set_yticks(np.linspace(0, 1, 6))
axs[0].set_ylabel("share of 100 closed-book questions")
axs[0].legend(fontsize=8, loc="upper left", ncol=3, handlelength=1.0, columnspacing=0.8)
fig.suptitle("Teaching a model to say it does not know", fontweight="bold")
print(labplot.save(fig, "lab13_outcomes"))
