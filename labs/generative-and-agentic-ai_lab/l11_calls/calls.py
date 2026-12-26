"""calls.py (Lab 11): making an agent's calls and answers more reliable at inference time.

    call_pattern(tools)              a regular expression for every well-formed call of the tools
    valid_prefix(text, pattern)      can text still grow into a well-formed call?
    constrained_choose(tok, pattern, end_id, top)   a choose(scores, ids) for agent.Generator: the best of the
                                     top tokens that keeps a call well-formed (answers are left free)
    majority(keys)                   the most common key and its share (self-consistency)
    grounded(traj)                   does the answer's first number or id appear in a tool result?
    workflow(question, shop)         a fixed pipeline: templates of the questions, then a fixed sequence of calls
    answer_key(task, answer)         what is compared when votes are counted                              (given)
    paraphrase(task, k)              the task asked in another wording                                     (given)
"""
import re

import regex

import agent

STRING = r'"(?:[^"\\]|\\.)*"'
NUMBER = r"-?[0-9]+(?:\.[0-9]+)?"


def call_pattern(tools):
    """The calls as the agent writes them (json.dumps with its default ", " and ": "): for each tool
    {"tool": "NAME", "args": {"K1": V1, "K2": V2}} with the tool's required properties in the schema's order.
    A value is NUMBER for type number; for type string it is "PATTERN" (the property's pattern without ^ and $)
    when the property has a pattern, else STRING. Join the tools' expressions with |, each in (?: ), so that
    regex.fullmatch(result, call_text) accepts exactly the well-formed calls."""
    # TODO 11.1: A grammar for the calls
    raise NotImplementedError("TODO 11.1")


def valid_prefix(text, pattern):
    """True when text is the beginning (or all) of some string that fully matches pattern: the third-party module
    regex (not re) does this with fullmatch(..., partial=True)."""
    # TODO 11.2: Prefixes of the grammar
    raise NotImplementedError("TODO 11.2")


def constrained_choose(tok, pattern, end_id, top=64):
    """Returns choose(scores, ids) for agent.Generator. Let prefix = tok.decode(ids). If prefix is not empty and does
    not start with "{", the reply is an answer: return the argmax. Otherwise try the top tokens of scores, best
    first: end_id is accepted only if prefix fully matches the pattern; another token i is accepted if
    tok.decode(ids + [i]) is a valid prefix, or (only when prefix is empty) does not start with "{". If none of the
    top tokens is accepted, return end_id."""
    # TODO 11.3: Constrained decoding, lazily
    raise NotImplementedError("TODO 11.3")


def majority(keys):
    """keys: answer keys of k samples (None for no answer). The most common key that is not None and its count
    divided by len(keys); ties go to the key seen first. (None, 0.0) when every key is None."""
    # TODO 11.4: Self-consistency
    raise NotImplementedError("TODO 11.4")


def grounded(traj):
    """True when the answer is not None and its first product id (P followed by four digits) or, if it has none,
    its first number appears in some tool message as a whole token (not inside a longer number: 2.5 is not in
    12.5 or 2.55)."""
    # TODO 11.5: A verifier: is the answer grounded?
    raise NotImplementedError("TODO 11.5")


TEMPLATES = [
    ("lookup", r"How much (\w+) is in 100 g of (.+) from (.+)\?"),
    ("lookup", r"What is the (\w+) content of (.+) from (.+), per 100 g\?"),
    ("lookup", r"Tell me the (\w+) in 100 g of (.+) by (.+)\."),
    ("scale", r"How much (?P<nut>\w+) is in (?P<g>\d+) g of (?P<name>.+) from (?P<brand>.+)\?"),
    ("scale", r"I will eat (?P<g>\d+) g of (?P<name>.+) from (?P<brand>.+)\. How much (?P<nut>\w+) is that\?"),
    ("compare", r"Which has (less|more) (\w+) per 100 g: (.+) from (.+) or (.+) from (.+)\?"),
    ("basket", r"(?:Add|Please put) (\d+) g of (.+) from (.+?) (?:to|in) my basket\."),
]


def find(shop, name, brand):
    """Given. Searches the shop for "NAME BRAND"; the first id of the result, or None."""
    res = shop.call("search", {"query": "%s %s" % (name, brand)})
    hit = re.match(r"(P\d{4})", res)
    return hit.group(1) if hit else None


def value(shop, pid, nut):
    """Given. The nutrient `nut` of product `pid` per 100 g, read from the shop's nutrition tool."""
    res = shop.call("nutrition", {"id": pid})
    return float(re.search(r"%s (-?[\d.]+)" % nut, res).group(1))


def workflow(question, shop):
    """Match the question against TEMPLATES in order (re.fullmatch); no match: return None. Then make the calls
    with shop.call, through find and value: search "NAME BRAND" and take the first id of the result; nutrition
    (not for basket); for scale calc "VALUE*G/100"; for basket basket_add. Return the answer text in the expert's
    words (agent.expert): the workflow needs no model, so its answers are right whenever the search is."""
    # TODO 11.6: A workflow
    raise NotImplementedError("TODO 11.6")


def answer_key(task, answer):
    """The part of an answer that votes are counted on: the first product id for compare, else the first number
    rounded to two decimals (None if there is none)."""
    if answer is None:
        return None
    if task["kind"] == "compare":
        m = re.search(r"P\d{4}", answer)
        return m.group(0) if m else None
    m = re.search(r"-?\d+(?:\.\d+)?", answer.replace(",", ""))
    return round(float(m.group(0)), 2) if m else None


def paraphrase(task, cat_by_id, k=0):
    """The same task in a wording that is not in the agent's training data (k picks one of two)."""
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
        q = q % ((r[0].product_name, r[0].brand, r[1].product_name, r[1].brand, way, nut) if k == 0 else
                 (r[0].product_name, r[0].brand, r[1].product_name, r[1].brand, way, nut))
    elif task["kind"] == "basket":
        q = ["I'd like %d grams of %s (%s) in the basket.", "Basket: %s by %s, %d g."][k]
        q = q % ((task["grams"], r[0].product_name, r[0].brand) if k == 0 else
                 (r[0].product_name, r[0].brand, task["grams"]))
    else:
        raise ValueError(task["kind"])
    return dict(task, question=q, id=task["id"] + "-p%d" % k)
