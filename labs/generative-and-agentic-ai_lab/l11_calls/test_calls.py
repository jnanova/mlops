"""Tests of calls.py (Lab 11). Run: make test (or python3 test_calls.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import regex  # noqa: E402
import torch  # noqa: E402

from labtest import check, report  # noqa: E402
import agent  # noqa: E402
import calls as C  # noqa: E402

# 11.1
pat = C.call_pattern(agent.TOOLS)
good = [agent.call_text("search", {"query": "Muesli Amazon solimo"}), agent.call_text("nutrition", {"id": "P0042"}),
        agent.call_text("calc", {"expression": "12.5*40/100"}), agent.call_text("basket_add", {"id": "P1234",
                                                                                              "grams": 250}),
        agent.call_text("send_message", {"to": "+91 98", "text": 'say "hi"'})]
check(all(regex.fullmatch(pat, g) for g in good), "the expert's calls all match")
bad = ['{"tool": "nutrition", "args": {"id": "P42"}}', '{"tool": "fly", "args": {}}',
       '{"tool": "basket_add", "args": {"id": "P1234", "grams": "250"}}',
       '{"tool": "basket_add", "args": {"grams": 250, "id": "P1234"}}', '{"tool":"calc","args":{"expression":"1"}}',
       '{"tool": "search", "args": {"query": "a"}} and more']
check(not any(regex.fullmatch(pat, b) for b in bad), "malformed calls do not")

# 11.2
check(C.valid_prefix("", pat) and C.valid_prefix('{"tool": "nu', pat), "beginnings are valid prefixes")
check(C.valid_prefix('{"tool": "nutrition", "args": {"id": "P00', pat), "a half-written id")
check(not C.valid_prefix('{"tool": "nutrition", "args": {"id": "X', pat), "an id that cannot be")
check(not C.valid_prefix('{"tools', pat), "a wrong key")
check(C.valid_prefix(good[1], pat), "a whole call is its own prefix")

# 11.3
from transformers import AutoTokenizer  # noqa: E402
tok = AutoTokenizer.from_pretrained(os.path.join(agent.MODELS, "foodgpt-chat"))
end = tok.convert_tokens_to_ids(agent.IM_END)
choose = C.constrained_choose(tok, pat, end, top=8000)
target = '{"tool": "nutrition", "args": {"id": "P0042"}}'
ids = []
for step in range(60):
    scores = torch.zeros(len(tok))
    for i in tok.encode("zzz qq !!", add_special_tokens=False):
        scores[i] = 5.0 if ids else -5.0                 # tempting junk (after the first token: at the start,
                                                         # a reply that is not a call may begin with anything)
    rest = target[len(tok.decode(ids)):]
    if rest:
        scores[tok.encode(rest, add_special_tokens=False)[0]] = 3.0   # the right continuation, less tempting
    scores[end] = 1.0
    c = choose(scores, ids)
    if c == end:
        break
    ids.append(c)
check(tok.decode(ids) == target, "the junk is refused; the call is written and then ended")
scores = torch.zeros(len(tok))
scores[tok.encode("The", add_special_tokens=False)[0]] = 9.0
check(tok.decode([choose(scores, [])]) == "The", "an answer may start freely")
a = tok.encode("The answer", add_special_tokens=False)
scores = torch.zeros(len(tok))
scores[tok.encode("{", add_special_tokens=False)[0]] = 9.0
check(choose(scores, a) == tok.encode("{", add_special_tokens=False)[0], "inside an answer anything goes")
scores = torch.zeros(len(tok))
scores[end] = 9.0
half = tok.encode('{"tool": "calc"', add_special_tokens=False)
check(choose(scores, half) != end, "a half call may not end")

# 11.4
check(C.majority([1.5, 2.0, 1.5, None, 2.0]) == (1.5, 0.4), "ties go to the first seen")
check(C.majority([None, None]) == (None, 0.0), "no answers")
check(C.majority(["P0001", "P0002", "P0002"]) == ("P0002", 2 / 3), "ids vote too")

# 11.5
msgs = [{"role": "tool", "content": "P0007 per 100 g: energy 120 kcal, fat 12.5 g, sugars 0.4 g"},
        {"role": "tool", "content": "= 5"}]
check(C.grounded(dict(answer="12.5 g of fat", messages=msgs)), "a number from a result")
check(C.grounded(dict(answer="5 g in 40 g", messages=msgs)), "a calc result")
check(not C.grounded(dict(answer="2.5 g of fat", messages=msgs)), "2.5 is not in 12.5")
check(not C.grounded(dict(answer="12.55 g", messages=msgs)), "12.55 is not 12.5")
check(not C.grounded(dict(answer="12 g", messages=msgs)), "12 is not 12.5")
check(C.grounded(dict(answer="P0007 has less fat", messages=msgs)), "an id from a result")
check(not C.grounded(dict(answer="P0008 has less fat: 12.5 g", messages=msgs)), "the id decides when there is one")
check(not C.grounded(dict(answer=None, messages=msgs)), "no answer")

# 11.6
cat = agent.catalogue()
tasks = agent.make_tasks(agent.catalogue("test"), 40, seed=11)
ok = []
for t in tasks:
    shop = agent.Shop(cat)
    ok.append(agent.check(t, C.workflow(t["question"], shop), shop))
check(all(ok), "the workflow solves the templated tasks (%d of %d)" % (sum(ok), len(ok)))
by = cat.set_index("id", drop=False)
by_id = {r.id: r for r in cat.itertuples(index=False)}
p = C.paraphrase(tasks[0], by_id)
check(p["question"] != tasks[0]["question"] and C.workflow(p["question"], agent.Shop(cat)) is None,
      "a paraphrase falls outside the templates")

report("test_calls")
