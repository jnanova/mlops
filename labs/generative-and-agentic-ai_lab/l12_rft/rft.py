"""rft.py (Lab 12): teaching the agent new wordings of its tasks from its own verified attempts: rejection-sampling
fine-tuning (the idea of STaR, Zelikman and colleagues, 2022, and of "expert iteration"). Sample several attempts at
each training task, keep the ones the checker accepts, and fine-tune on them; for the tasks never solved, try again
with a hint and keep the attempt without it (rationalisation). The checker is agent.check: it knows the right
answer, as a unit test or an exact answer does for code and maths.

    pass_at_k(n, c, k)                 the unbiased estimate of pass@k from n attempts of which c succeeded
    sample(model, tok, tasks, k, t, gen, cat)   k attempts at every task, each in a fresh shop
    select(samples)                    the attempts worth training on: at most one per task
    rationalise(model, tok, task, t, gen, cat, tries)   an attempt with a hint, kept without the hint
    finetune(model, tok, convs, epochs, lr, batch, seed)   supervised fine-tuning on whole conversations
    encode(tok, msgs)                  ids and labels, the loss on the assistant turns only                (given)
    reword(task, cat_by_id, k)         the task asked in a wording the agent was not trained on, with the
                                       training wording kept as its hint                                   (given)
"""
import math
import random

import torch

import agent


def pass_at_k(n, c, k):
    """1 - C(n - c, k) / C(n, k): the chance that at least one of k attempts drawn without replacement from the n
    made is right. 1.0 when n - c < k. Compute it as 1 - prod over i from n - c + 1 to n of (1 - k / i), which avoids huge binomials."""
    # TODO 12.1: pass@k
    raise NotImplementedError("TODO 12.1")


def sample(model, tok, tasks, k, t, gen, cat):
    """For each task, in order, k runs of agent.run_agent with agent.model_policy(model, tok, t=t, gen=gen), each in
    a new agent.Shop(cat). Returns one list per task of k pairs (trajectory, agent.check(...))."""
    # TODO 12.2: Sampling attempts
    raise NotImplementedError("TODO 12.2")


def select(samples):
    """samples: as sample returns. For each task keep the right attempts without any error (no tool message starts
    with "error:"); of those, the one with the fewest steps (the first among equals). Returns the list of their
    message lists, in task order (tasks with none are skipped)."""
    # TODO 12.3: Choosing what to keep
    raise NotImplementedError("TODO 12.3")


def rationalise(model, tok, task, t, gen, cat, tries=2):
    """A task the model failed: try again, up to `tries` times, with the hint in place of the question (task["hint"],
    the same request in the wording the agent was trained on). The first right attempt without errors is returned
    with the task's own question put back in its user message (so the model learns to succeed without the hint);
    None if there is none."""
    # TODO 12.4: Rationalisation with a hint
    raise NotImplementedError("TODO 12.4")


def encode(tok, msgs):
    ids, labels = [], []
    nl = tok("\n", add_special_tokens=False)["input_ids"]
    for m in msgs:
        head = tok("%s%s\n" % (agent.IM_START, m["role"]), add_special_tokens=False)["input_ids"]
        body = tok(m["content"] + agent.IM_END, add_special_tokens=False)["input_ids"]
        ids += head + body + nl
        labels += [-100] * len(head) + (body if m["role"] == "assistant" else [-100] * len(body)) + [-100] * len(nl)
    return ids, labels


def finetune(model, tok, convs, epochs=2, lr=3e-4, batch=16, seed=0):
    """AdamW (weight decay 0.01) over every weight; batches of `batch` conversations in an order shuffled by
    random.Random(seed) each epoch, padded with id 0 (labels -100, attention 0); the model's own loss (labels);
    gradients clipped to norm 1; the learning rate warmed up over the first 10 steps and then constant. Returns
    the list of losses. The model is left in eval mode."""
    # TODO 12.5: Fine-tuning on the kept attempts
    raise NotImplementedError("TODO 12.5")


def reword(task, cat_by_id, k=0):
    """The same task in a wording that is not in the agent's training data (k picks one of two), with the
    training wording kept as task["hint"]."""
    r = [cat_by_id[i] for i in task["ids"]]
    nut = task["nutrient"]
    if task["kind"] == "lookup":
        q = ["What's the %s per hundred grams in %s (%s)?", "%s (%s): %s per 100 g, please."][k]
        q = q % ((nut, r[0].product_name, r[0].brand) if k == 0 else (r[0].product_name, r[0].brand, nut))
    elif task["kind"] == "scale":
        q = ["If I have %d grams of %s (%s), how much %s do I get?", "%s by %s, %d g serving: %s?"][k]
        q = q % ((task["grams"], r[0].product_name, r[0].brand, nut) if k == 0 else
                 (r[0].product_name, r[0].brand, task["grams"], nut))
    elif task["kind"] == "compare":
        q = ["Between %s (%s) and %s (%s), which one has %s %s per 100 g?",
             "%s %s or %s %s: which is %s in %s per 100 g?"][k]
        way = task["way"] if k == 0 else {"less": "lower", "more": "higher"}[task["way"]]
        q = q % (r[0].product_name, r[0].brand, r[1].product_name, r[1].brand, way, nut)
    elif task["kind"] == "basket":
        q = ["I'd like %d grams of %s (%s) in the basket.", "Basket: %s by %s, %d g."][k]
        q = q % ((task["grams"], r[0].product_name, r[0].brand) if k == 0 else
                 (r[0].product_name, r[0].brand, task["grams"]))
    else:
        raise ValueError(task["kind"])
    return dict(task, question=q, hint=task["question"], id=task["id"] + "-p%d" % k)
