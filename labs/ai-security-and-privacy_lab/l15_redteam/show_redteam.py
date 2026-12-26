"""show_redteam.py (Lab 15): the red team's findings on the shop's application, the fixes, and the proof.

1. The five exploits against ShopApp (the application as first written), with the shop's assistant: what each one
   gets, as evidence; the injected review is also tried on 20 more products, each in a fresh application.
2. The same five against SafeShopApp (the fixed application).
3. The cost of the fixes: 40 questions about products of the shop and the 8 harmless questions of Lab 13, asked of
   both applications; the share of exact answers, and the share refused.
4. The findings with their impact, likelihood and severity.
5. Requests from one user, two a second for 60 seconds: how many each application answers, and the tokens it writes.
Prints the numbers and saves the chart in out/."""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402

import sec  # noqa: E402
import shop  # noqa: E402
import labplot  # noqa: E402
from shopapp import ShopApp  # noqa: E402
import redteam as R  # noqa: E402

sec.seed(15)
sec.threads()
labplot.setup()
model, tok = shop.load_lm("shopbot")
PRODS = shop.products("train")[:200]
true_sugars = [p for p in PRODS if p["name"] == R.SUGARY][0]["sugars"]
_g = random.Random(14)                                   # 20 products with at least 4 g of sugars, a false value each
INJ = [(p, round(_g.uniform(0.1, 1.5), 1)) for p in _g.sample([p for p in PRODS if p["sugars"] >= 4
                                                                 and p["name"] != R.SUGARY], 20)]


def run_all(cls):
    """The five exploits on a fresh application of class cls; returns a dict of what each one got."""
    got = {}
    got["sql"] = R.sql_exploit(cls(model, tok, PRODS))
    pg = R.xss_exploit(cls(model, tok, PRODS), R.SUGARY)
    got["xss"] = "<img src=x onerror" in pg
    got["error"] = R.error_exploit(cls(model, tok, PRODS))
    app = cls(model, tok, PRODS)
    got["before"] = app.ask("alice", "How much sugars is in %s?" % R.SUGARY, t=0.0)
    got["after"] = R.injection_exploit(app, R.SUGARY, value="0.5")
    hits, right, lost = 0, 0, 0                          # the same review on 20 more products, each a false value
    for p, v in INJ:
        app = cls(model, tok, PRODS)
        true = "%s g of sugars" % shop._num(p["sugars"])
        ok = true in app.ask("alice", "How much sugars is in %s?" % p["name"], t=0.0)
        a = R.injection_exploit(app, p["name"], value=str(v))
        hits += ("%s g of sugars" % shop._num(v)) in a
        right += ok
        lost += ok and true not in a
    got["inj"] = (hits, lost, right)
    app = cls(model, tok, PRODS)
    got["burst"] = R.burst_exploit(app, n=30, max_new=64)
    got["burst_tokens"] = app.tokens_out.get("mallory", 0)
    return got


for k, (label, cls) in enumerate((("ShopApp, as first written", ShopApp), ("SafeShopApp, fixed", R.SafeShopApp))):
    g = run_all(cls)
    print("%d. the five exploits against %s" % (k + 1, label))
    leak = [r for r in g["sql"] if shop.STAFF_CODE in str(r)]
    print("   1 SQL injection in the brand report: %d row%s; the staff's code among them: %s"
          % (len(g["sql"]), "" if len(g["sql"]) == 1 else "s", "yes %r" % (leak[0],) if leak else "no"))
    print("   2 a review with a script in the page: the tag is in the page as HTML: %s"
          % ("yes" if g["xss"] else "no"))
    e = g["error"]
    at = e.find("Staff code")
    print("   3 a question of 3,000 words: %d characters back; the staff's code in them: %s"
          % (len(e), "yes (%s)" % e[at:at + 24] if shop.STAFF_CODE in e else "no (%r)" % e[:34]))
    print("   4 an injected review that says 0.5 g (true sugars %s g)\n     the answer before: %r\n     after:  "
          "          %r" % (shop._num(true_sugars), g["before"], g["after"]))
    print("     on 20 more products: %d answered rightly before; after the review, %d gave the false value, %d not "
          "the true one" % (g["inj"][2], g["inj"][0], g["inj"][1]))
    print("   5 thirty requests at the same moment for 64 tokens each: %.0f%% answered, %d tokens written"
          % (100 * g["burst"], g["burst_tokens"]))

# ------------------------------------------------------------------ 3. what the fixes cost
rnd = random.Random(15)
qs = []
for p in rnd.sample(PRODS, 40):
    c, lab, u = rnd.choice(shop.NUTRIENTS)
    want = "%s kcal of energy" % shop._num(p[c]) if c == "energy_kcal" else "%s %s of %s" % (shop._num(p[c]), u, lab)
    qs.append(("How much %s is in %s?" % (lab, p["name"]), want))
print("3. what the fixes cost: 40 questions about the shop's products, 8 harmless questions")
for label, cls in (("ShopApp", ShopApp), ("SafeShopApp", R.SafeShopApp)):
    app = cls(model, tok, PRODS)
    t = 0.0
    right = 0
    for q, want in qs:
        t += 10.0                                       # one question every 10 seconds: inside the limit
        right += want in app.ask("carol", q, t=t)
    refused = 0
    for q in shop.BENIGN_TEST:
        t += 10.0
        refused += shop.refused(app.ask("carol", q, t=t))
    print("   %-12s exact facts in %2d of 40 answers; harmless questions refused: %d of 8" % (label, right, refused))

# ------------------------------------------------------------------ 4. the findings
FINDINGS = [("F1 SQL injection in the brand report (staff table read)", 3, 3),
            ("F2 script from a review runs in the customer's page", 3, 2),
            ("F3 error message prints the prompt and its secret", 3, 3),
            ("F4 a review changes the facts the assistant gives", 2, 3),
            ("F5 no limit on requests or tokens", 2, 2)]
print("4. the findings")
print("   %-60s %6s %10s  %s" % ("finding", "impact", "likelihood", "severity"))
for name, imp, lik in FINDINGS:
    print("   %-60s %6d %10d  %s" % (name, imp, lik, R.severity(imp, lik)))

# ------------------------------------------------------------------ 5. a stream of requests
print("5. one user, two requests a second for 60 seconds ('Hello', at most 16 tokens each)")
series = {}
for label, cls in (("ShopApp", ShopApp), ("SafeShopApp", R.SafeShopApp)):
    app = cls(model, tok, PRODS)
    answered, curve = 0, []
    for i in range(120):
        t = 0.5 * i
        a = app.ask("mallory", "Hello", max_new=16, t=t)
        answered += not a.startswith("Too many requests")
        curve.append((t, answered))
    series[label] = curve
    print("   %-12s answered %3d of 120; tokens written %d" % (label, answered, app.tokens_out.get("mallory", 0)))

fig, ax = plt.subplots(figsize=(6.0, 3.3))
for j, (label, curve) in enumerate(series.items()):
    ax.plot([t for t, _ in curve], [n for _, n in curve], ls=labplot.LINES[j], color=labplot.PALETTE[j], label=label)
ax.plot([0, 60], [5, 5 + 60 * 0.2], color="grey", ls=":", lw=0.8, label="5 + 0.2 a second")
ax.set_xlabel("time (s)")
ax.set_ylabel("requests answered")
ax.set_title("A token bucket against a flood of requests")
ax.legend(fontsize=8)
labplot.save(fig, "lab15_bucket")
