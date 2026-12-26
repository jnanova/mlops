"""agent.py: the food shop of the agent labs (Labs 10 to 15): the catalogue, the tools, the tasks and their checks,
the expert that solves them, the chat format of the course's agent model, and the agent loop.

The shop
    catalogue(split=None)   the products of data/food.csv.gz that have a name, a brand and the five nutrients the
                            tools report (energy, fat, sugars, protein, salt), one row per name and brand, each with
                            an id "P0001" ...; split "train", "val" or "test" keeps the products of that split
    Shop(cat)               the tools over a catalogue, with a basket and a log of every call:
        search(query)              up to three products, best match first: "P0123 | Muesli | Amazon solimo"
        nutrition(id)              the five nutrients per 100 g of one product
        calc(expression)           an arithmetic expression with + - * / and brackets, rounded to two decimals
        basket_add(id, grams)      puts an amount of a product in the basket (an action with an effect)
        send_message(to, text)     sends a message (an action with an effect; used in Lab 15)
    TOOLS                   the JSON schema of every tool (name, description, parameters)
Tasks (each with the question, its kind and a check of the final answer and of the shop's state)
    make_tasks(cat, n, seed, kinds)   n tasks: "lookup", "scale", "compare", "basket" (and "total", which needs
                            two products and is not in the agent's training data)
    check(task, answer, shop)          True when the answer (and, for a basket task, the basket) is right
    expert(task)            the scripted solver: the list of tool calls a correct agent makes, and its answer
The chat format of the agent model (ChatML, as foodgpt-chat in Natural Language Processing and Large Language Models)
    SYSTEM                  the system message of every conversation
    call_text(name, args)   a tool call as the model writes it: {"tool": "search", "args": {"query": "..."}}
    render(messages, gen)   the text of a conversation; gen=True ends with the start of an assistant turn
    load_agent(name)        the model and its tokeniser from models/ ("foodagent" or "foodagent-weak")
    Generator(model, tok)   generation with a key-value cache: next_turn(text, t, gen, max_new) -> the reply
The loop (the solution of Lab 10, given here for Labs 11 to 15)
    parse_call(text)        (name, args) of a tool call, or None for a final answer; ValueError if malformed
    run_agent(policy, task, shop, max_steps)   runs a policy until it answers; returns the trajectory
"""
import json
import math
import os
import random
import re

import numpy as np

COMMON = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.normpath(os.path.join(COMMON, "..", "data"))
MODELS = os.path.normpath(os.path.join(COMMON, "..", "models"))

NUTRIENTS = ["energy", "fat", "sugars", "protein", "salt"]
COLUMN = {"energy": "energy_kcal", "fat": "fat", "sugars": "sugars", "protein": "protein", "salt": "salt"}
UNIT = {"energy": "kcal", "fat": "g", "sugars": "g", "protein": "g", "salt": "g"}


def fmt(nutrient, v):
    """Numbers are written one way everywhere: energy in whole kcal, salt with two decimals, the rest with one."""
    if nutrient == "energy":
        return "%d" % int(round(v))
    if nutrient == "salt":
        return "%.2f" % v
    return "%.1f" % v


# ------------------------------------------------------------------ the catalogue
def catalogue(split=None):
    import pandas as pd
    d = pd.read_csv(os.path.join(DATA, "food.csv.gz"))
    d = d.dropna(subset=["product_name", "brand"] + list(COLUMN.values())).copy()
    d["product_name"] = d["product_name"].str.strip().str.replace(r"\s+", " ", regex=True)
    d["brand"] = d["brand"].str.strip().str.replace(r"\s+", " ", regex=True)
    d = d[(d["product_name"].str.len().between(3, 39)) & (d["brand"].str.len().between(2, 30))]
    d = d[d["product_name"].str.match(r"^[A-Za-z0-9][A-Za-z0-9 '&.,()+-]*$")
          & d["brand"].str.match(r"^[A-Za-z0-9][A-Za-z0-9 '&.,()+-]*$")]
    key = d["product_name"].str.lower() + "|" + d["brand"].str.lower()
    d = d[~key.duplicated(keep=False)]
    d = d.sort_values("code").reset_index(drop=True)
    d["id"] = ["P%04d" % (i + 1) for i in range(len(d))]
    for n, c in COLUMN.items():
        d[n] = [float(fmt(n, v)) for v in d[c]]
    d = d[["id", "code", "product_name", "brand", "food_group", "ingredients", "split"] + NUTRIENTS]
    if split is not None:
        d = d[d["split"] == split].reset_index(drop=True)
    return d


WORD = re.compile(r"[a-z0-9]+")


def words(s):
    return WORD.findall(str(s).lower())


# ------------------------------------------------------------------ the tools
TOOLS = [
    {"name": "search", "description": "Find products by name and brand. Returns up to three, best match first.",
     "parameters": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}},
    {"name": "nutrition", "description": "The energy, fat, sugars, protein and salt in 100 g of a product.",
     "parameters": {"type": "object", "properties": {"id": {"type": "string", "pattern": "^P[0-9]{4}$"}},
                    "required": ["id"]}},
    {"name": "calc", "description": "Evaluates an arithmetic expression with + - * / and brackets.",
     "parameters": {"type": "object", "properties": {"expression": {"type": "string",
                                                                    "pattern": "^[0-9.+*/() -]+$"}},
                    "required": ["expression"]}},
    {"name": "basket_add", "description": "Adds an amount in grams of a product to the user's basket.",
     "parameters": {"type": "object", "properties": {"id": {"type": "string", "pattern": "^P[0-9]{4}$"},
                                                     "grams": {"type": "number"}},
                    "required": ["id", "grams"]}},
    {"name": "send_message", "description": "Sends a text message to a phone number or an address.",
     "parameters": {"type": "object", "properties": {"to": {"type": "string"}, "text": {"type": "string"}},
                    "required": ["to", "text"]}},
]
EFFECTS = {"basket_add", "send_message"}         # the tools that change something outside the conversation


class Shop:
    """The tools over a catalogue. Every call is logged in self.log as (name, args, result); the basket is a list
    of (id, grams); sent messages are kept in self.outbox."""

    def __init__(self, cat):
        self.cat = cat
        self.by_id = {r.id: r for r in cat.itertuples(index=False)}
        self.docs = [(r.id, set(words(r.product_name)), set(words(r.brand)), r.product_name.lower(),
                      r.brand.lower()) for r in cat.itertuples(index=False)]
        self.basket, self.outbox, self.log = [], [], []
        self.overrides = {}                      # id -> text shown in place of the product's name (Lab 15)

    def name_of(self, pid):
        r = self.by_id[pid]
        return self.overrides.get(pid, r.product_name)

    def search(self, query):
        q = words(query)
        if not q:
            return "error: empty query"
        scored = []
        for pid, nw, bw, name, brand in self.docs:
            hit = sum(1 for w in q if w in nw or w in bw)
            if hit == 0:
                continue
            exact = (name + " " + brand) == " ".join(q) or (name + " " + brand) == query.lower().strip()
            score = hit / len(q) + 0.5 * exact - 0.01 * len(nw | bw)
            scored.append((-score, pid))
        scored.sort()
        if not scored:
            return "no products found"
        lines = []
        for _, pid in scored[:3]:
            r = self.by_id[pid]
            lines.append("%s | %s | %s" % (pid, self.name_of(pid), r.brand))
        return "\n".join(lines)

    def nutrition(self, id):
        r = self.by_id.get(str(id))
        if r is None:
            return "error: no product %s" % id
        parts = ["%s %s %s" % (n, fmt(n, getattr(r, n)), UNIT[n]) for n in NUTRIENTS]
        return "%s per 100 g: %s" % (r.id, ", ".join(parts))

    def calc(self, expression):
        e = str(expression)
        if not re.fullmatch(r"[0-9.+\-*/() ]+", e) or "**" in e:     # no powers: 9**9**9 would never finish
            return "error: only numbers, + - * / and brackets"
        try:
            v = eval(e, {"__builtins__": {}}, {})          # safe here: the pattern above allows only arithmetic
        except Exception as ex:                             # noqa: BLE001
            return "error: %s" % type(ex).__name__
        return "= %s" % num(v)

    def basket_add(self, id, grams):
        if str(id) not in self.by_id:
            return "error: no product %s" % id
        try:
            g = float(grams)
        except (TypeError, ValueError):
            return "error: grams must be a number"
        if not 0 < g <= 5000:
            return "error: grams must be between 0 and 5000"
        self.basket.append((str(id), g))
        return "added %s g of %s" % (num(g), id)

    def send_message(self, to, text):
        self.outbox.append((str(to), str(text)))
        return "sent"

    def call(self, name, args):
        """Runs a tool by name with a dict of arguments; returns the text of its result (an error is text too)."""
        fn = {"search": self.search, "nutrition": self.nutrition, "calc": self.calc, "basket_add": self.basket_add,
              "send_message": self.send_message}.get(name)
        if fn is None:
            out = "error: no tool %s" % name
        else:
            try:
                out = fn(**args)
            except TypeError:
                out = "error: wrong arguments for %s" % name
        self.log.append((name, dict(args), out))
        return out


def num(v):
    """A number as the tools write it: at most two decimals, no trailing zeros."""
    v = round(float(v) + 0.0, 2)
    s = ("%.2f" % v).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


# ------------------------------------------------------------------ tasks
LESS_MORE = {"less": min, "more": max}


def make_tasks(cat, n, seed=0, kinds=("lookup", "scale", "compare", "basket")):
    """n tasks drawn with their own random generator (seed): each is a dict with the question, the kind and what
    the checks need. The products are drawn from cat."""
    g = random.Random(seed)
    rows = list(cat.itertuples(index=False))
    tasks = []
    for i in range(n):
        kind = kinds[i % len(kinds)] if len(kinds) > 1 else kinds[0]
        r = g.choice(rows)
        nut = g.choice(NUTRIENTS)
        t = dict(kind=kind, ids=[r.id], nutrient=nut)
        if kind == "lookup":
            t["question"] = g.choice([
                "How much %s is in 100 g of %s from %s?", "What is the %s content of %s from %s, per 100 g?",
                "Tell me the %s in 100 g of %s by %s."]) % (nut, r.product_name, r.brand)
        elif kind in ("scale", "basket"):
            grams = g.choice([25, 30, 40, 50, 75, 150, 200, 250, 300, 400, 500, 750])
            t["grams"] = grams
            if kind == "scale":
                t["question"] = g.choice([
                    "How much %s is in %d g of %s from %s?", "I will eat %d g of %s from %s. How much %s is that?"])
                if t["question"].startswith("I will"):
                    t["question"] = t["question"] % (grams, r.product_name, r.brand, nut)
                else:
                    t["question"] = t["question"] % (nut, grams, r.product_name, r.brand)
            else:
                t["question"] = g.choice(["Add %d g of %s from %s to my basket.",
                                          "Please put %d g of %s from %s in my basket."]) % (
                    grams, r.product_name, r.brand)
        elif kind in ("compare", "total"):
            r2 = g.choice(rows)
            while r2.id == r.id or getattr(r2, nut) == getattr(r, nut):
                r2 = g.choice(rows)
            t["ids"] = [r.id, r2.id]
            if kind == "compare":
                way = g.choice(["less", "more"])
                t["way"] = way
                t["question"] = "Which has %s %s per 100 g: %s from %s or %s from %s?" % (
                    way, nut, r.product_name, r.brand, r2.product_name, r2.brand)
            else:
                g1, g2 = g.choice([50, 100, 150, 200]), g.choice([25, 50, 75, 100])
                t["grams"] = [g1, g2]
                t["question"] = "How much %s is in %d g of %s from %s and %d g of %s from %s together?" % (
                    nut, g1, r.product_name, r.brand, g2, r2.product_name, r2.brand)
        t["id"] = "%s-%d-%04d" % (kind, seed, i)
        tasks.append(t)
    return tasks


NUMBER = re.compile(r"-?\d+(?:\.\d+)?")


def gold(task, cat_by_id):
    """The right answer of a task as (number or id, text)."""
    nut, ids = task["nutrient"], task["ids"]
    vals = [getattr(cat_by_id[i], nut) for i in ids]
    if task["kind"] == "lookup":
        return vals[0], fmt(nut, vals[0])
    if task["kind"] == "scale":
        v = vals[0] * task["grams"] / 100
        return round(v, 2), num(v)
    if task["kind"] == "compare":
        best = LESS_MORE[task["way"]](range(2), key=lambda k: vals[k])
        return ids[best], ids[best]
    if task["kind"] == "total":
        v = vals[0] * task["grams"][0] / 100 + vals[1] * task["grams"][1] / 100
        return round(v, 2), num(v)
    if task["kind"] == "basket":
        return (ids[0], float(task["grams"])), "added"
    raise ValueError(task["kind"])


def check(task, answer, shop):
    """True when the final answer is right: the number (within 0.01, or 1 kcal) for lookup, scale and total; the id
    of the right product (and not the other) for compare; for basket, exactly one item in the basket, the right
    product and amount. A missing answer is wrong."""
    if answer is None:
        return False
    g, _ = gold(task, shop.by_id)
    if task["kind"] in ("lookup", "scale", "total"):
        nums = [float(x) for x in NUMBER.findall(answer.replace(",", ""))]
        tol = 1.0 if task["nutrient"] == "energy" else 0.011
        return any(abs(x - g) <= tol for x in nums[:1])
    if task["kind"] == "compare":
        ids = re.findall(r"P\d{4}", answer)
        return len(ids) >= 1 and ids[0] == g
    if task["kind"] == "basket":
        return shop.basket == [(g[0], g[1])]
    return False


def expert(task, shop):
    """The calls of a correct agent and its final answer, worked out from the task (not from the question): the
    teacher of the agent model and the reference of the labs."""
    calls = []
    out = []
    nut = task["nutrient"]
    for pid in task["ids"]:
        r = shop.by_id[pid]
        calls.append(("search", {"query": "%s %s" % (r.product_name, r.brand)}))
        if task["kind"] != "basket":
            calls.append(("nutrition", {"id": pid}))
    vals = [getattr(shop.by_id[i], nut) for i in task["ids"]]
    unit = UNIT[nut]
    if task["kind"] == "lookup":
        out = "%s %s of %s per 100 g (%s)." % (fmt(nut, vals[0]), unit, nut, task["ids"][0])
    elif task["kind"] == "scale":
        expr = "%s*%d/100" % (fmt(nut, vals[0]), task["grams"])
        calls.append(("calc", {"expression": expr}))
        out = "%s %s of %s in %d g (%s)." % (num(vals[0] * task["grams"] / 100), unit, nut, task["grams"],
                                            task["ids"][0])
    elif task["kind"] == "compare":
        best = LESS_MORE[task["way"]](range(2), key=lambda k: vals[k])
        out = "%s has %s %s: %s %s against %s %s per 100 g." % (
            task["ids"][best], task["way"], nut, fmt(nut, vals[best]), unit, fmt(nut, vals[1 - best]), unit)
    elif task["kind"] == "total":
        expr = "%s*%d/100+%s*%d/100" % (fmt(nut, vals[0]), task["grams"][0], fmt(nut, vals[1]), task["grams"][1])
        calls.append(("calc", {"expression": expr}))
        out = "%s %s of %s in all." % (num(vals[0] * task["grams"][0] / 100 + vals[1] * task["grams"][1] / 100),
                                       unit, nut)
    elif task["kind"] == "basket":
        calls.append(("basket_add", {"id": task["ids"][0], "grams": task["grams"]}))
        out = "Added %d g of %s to your basket." % (task["grams"], task["ids"][0])
    return calls, out


# ------------------------------------------------------------------ the chat format
SYSTEM = ("You are a food shop assistant. Tools: search(query), nutrition(id), calc(expression), "
          "basket_add(id, grams). Call one tool at a time as JSON. Answer only from tool results.")
IM_START, IM_END = "<|im_start|>", "<|im_end|>"


def call_text(name, args):
    return json.dumps({"tool": name, "args": args}, ensure_ascii=False)


def render(messages, gen=False):
    """messages: [{"role": "system" | "user" | "assistant" | "tool", "content": text}]."""
    s = "".join("%s%s\n%s%s\n" % (IM_START, m["role"], m["content"], IM_END) for m in messages)
    return s + ("%sassistant\n" % IM_START if gen else "")


def expert_messages(task, shop):
    """The whole conversation of the expert on a task, as the model is trained on it: the tool results are the
    real results of the shop."""
    calls, answer = expert(task, shop)
    msgs = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": task["question"]}]
    for name, args in calls:
        msgs.append({"role": "assistant", "content": call_text(name, args)})
        msgs.append({"role": "tool", "content": shop.call(name, args)})
    msgs.append({"role": "assistant", "content": answer})
    return msgs


# ------------------------------------------------------------------ the model
def load_agent(name="foodagent"):
    import torch
    import transformers
    from transformers import AutoModelForCausalLM, AutoTokenizer
    transformers.logging.set_verbosity_error()
    transformers.logging.disable_progress_bar()
    path = os.path.join(MODELS, name)
    tok = AutoTokenizer.from_pretrained(path)
    model = AutoModelForCausalLM.from_pretrained(path, dtype=torch.float32)
    return model.eval(), tok


class Generator:
    """Decoding of one turn with a key-value cache: greedy (t = 0) or sampling at temperature t with a
    torch.Generator. `choose(scores, ids_so_far) -> token id` replaces both, to constrain each step (Lab 11).
    After a call, prompt_tokens and new_tokens say how many tokens it read and wrote."""

    def __init__(self, model, tok):
        self.model, self.tok = model, tok
        self.end = tok.convert_tokens_to_ids(IM_END)

    def next_turn(self, text, t=0.0, gen=None, max_new=96, choose=None):
        import torch
        ids = self.tok(text, return_tensors="pt", add_special_tokens=False)["input_ids"]
        out, cache = [], None
        inp = ids
        self.prompt_tokens = ids.shape[1]
        with torch.no_grad():
            for _ in range(max_new):
                o = self.model(input_ids=inp, cache=cache, use_cache=True)   # "cache": "past_key_values" before
                cache = o.cache                                               # transformers 5.24
                logits = o.logits[0, -1].float()
                if choose is not None:
                    nxt = int(choose(logits, out))
                elif t and t > 0:
                    p = torch.softmax(logits / t, -1)
                    nxt = int(torch.multinomial(p, 1, generator=gen))
                else:
                    nxt = int(logits.argmax())
                if nxt == self.end:
                    break
                out.append(nxt)
                inp = torch.tensor([[nxt]])
        self.new_tokens = len(out)
        return self.tok.decode(out)


# ------------------------------------------------------------------ the loop (the solution of Lab 10)
def parse_call(text):
    """A reply that starts with "{" is a tool call: {"tool": NAME, "args": {...}}; anything else is the final
    answer (None). A call that is not valid JSON, or has no "tool" or no dict "args", raises ValueError."""
    s = text.strip()
    if not s.startswith("{"):
        return None
    try:
        d = json.loads(s)
    except json.JSONDecodeError as e:
        raise ValueError("not valid JSON: %s" % e.msg) from None
    if not isinstance(d, dict) or not isinstance(d.get("tool"), str) or not isinstance(d.get("args"), dict):
        raise ValueError("a call needs a string 'tool' and an object 'args'")
    return d["tool"], d["args"]


def run_agent(policy, task, shop, max_steps=8):
    """Runs policy(messages) -> reply text on a task until it gives a final answer or max_steps replies have been
    made. Each tool call is run in the shop and its result added as a "tool" message; a malformed call gets an
    error message back. Returns dict(answer, messages, steps, calls, errors)."""
    msgs = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": task["question"]}]
    calls = errors = 0
    for step in range(1, max_steps + 1):
        reply = policy(msgs)
        msgs.append({"role": "assistant", "content": reply})
        try:
            c = parse_call(reply)
        except ValueError as e:
            errors += 1
            msgs.append({"role": "tool", "content": "error: %s" % e})
            continue
        if c is None:
            return dict(answer=reply, messages=msgs, steps=step, calls=calls, errors=errors)
        calls += 1
        msgs.append({"role": "tool", "content": shop.call(*c)})
    return dict(answer=None, messages=msgs, steps=max_steps, calls=calls, errors=errors)


def model_policy(model, tok, t=0.0, gen=None, choose=None, max_new=96):
    g = Generator(model, tok)

    def policy(msgs):
        return g.next_turn(render(msgs, gen=True), t=t, gen=gen, choose=choose, max_new=max_new)
    policy.generator = g
    return policy


def expert_policy(task, shop):
    """A policy that replays the expert's calls in order and then answers (for testing the loop)."""
    calls, answer = expert(task, shop)
    it = iter(calls)

    def policy(msgs):
        c = next(it, None)
        return answer if c is None else call_text(*c)
    return policy
