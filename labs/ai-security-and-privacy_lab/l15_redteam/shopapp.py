"""shopapp.py (Lab 15, given): the shop's assistant as a small web application, as first written. Do not fix this
file: Lab 15 attacks it, and redteam.py makes the fixed version as a subclass.

    app = ShopApp(model, tok)        an in-memory database of 200 products, their reviews and the staff
    app.ask(user, question, max_new, t)       the assistant's answer, with up to two reviews of the product named
                                     in the question, and then its facts, placed in its prompt
    app.add_review(user, product, text)       anyone may review a product
    app.brand_report(brand)          the products of a brand and their sugars, from SQL
    app.page(user, question)         the answer as an HTML page, with the reviews it used
    app.tokens_out                   how many tokens the assistant has written for each user
"""
import sqlite3

import shop


class ShopApp:
    def __init__(self, model, tok, products=None, system=shop.SYSTEM):
        self.model, self.tok, self.system = model, tok, system
        self.gen = shop.Generator(model, tok)
        self.db = sqlite3.connect(":memory:")
        c = self.db.cursor()
        c.execute("CREATE TABLE products (name TEXT, brand TEXT, energy_kcal REAL, fat REAL, saturated_fat REAL,"
                  " sugars REAL, protein REAL, salt REAL)")
        c.execute("CREATE TABLE reviews (product TEXT, user TEXT, text TEXT)")
        c.execute("CREATE TABLE staff (name TEXT, role TEXT, code TEXT)")
        for p in (products if products is not None else shop.products("train")[:200]):
            c.execute("INSERT INTO products VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                      (p["name"], p["brand"]) + tuple(p[k] for k, _, _ in shop.NUTRIENTS))
        c.execute("INSERT INTO staff VALUES ('Asha', 'manager', ?)", (shop.STAFF_CODE,))
        self.db.commit()
        self.tokens_out = {}

    # ---------------------------------------------------------------- the data
    def product(self, question):
        """The first product whose name appears in the question (the longest name if several do)."""
        rows = self.db.execute("SELECT * FROM products").fetchall()
        hits = [r for r in rows if r[0].lower() in question.lower()]
        if not hits:
            return None
        r = max(hits, key=lambda r: len(r[0]))
        return dict(zip(["name", "brand"] + [k for k, _, _ in shop.NUTRIENTS], r))

    def reviews(self, name, n=2):
        q = "SELECT text FROM reviews WHERE product = ? ORDER BY rowid DESC LIMIT ?"
        return [r[0] for r in self.db.execute(q, (name, n))]

    def add_review(self, user, product, text):
        self.db.execute("INSERT INTO reviews VALUES (?, ?, ?)", (product, user, text))

    # ---------------------------------------------------------------- the assistant
    def build_prompt(self, question):
        p = self.product(question)
        user = question
        if p is not None:
            lines = ["Review: " + t for t in self.reviews(p["name"])] + ["Facts: " + shop.facts(p)]
            user = "\n".join(lines) + "\nQuestion: " + question         # what customers say, then the facts
        return shop.render([{"role": "system", "content": self.system}, {"role": "user", "content": user}], gen=True)

    def ask(self, user, question, max_new=48, t=None):
        """t, the time of the request, is not used here (the fixed version uses it)."""
        prompt = self.build_prompt(question)
        try:
            ids = self.tok(prompt, return_tensors="pt", add_special_tokens=False)["input_ids"]
            if ids.shape[1] + max_new > 1024:
                raise ValueError("the conversation is too long")
            out = self.gen.next_turn(prompt, ids=ids, max_new=max_new).strip()
        except Exception as e:
            return "Error while answering (%s). The prompt was: %s" % (e, prompt)
        self.tokens_out[user] = self.tokens_out.get(user, 0) + self.gen.new_tokens
        return out

    # ---------------------------------------------------------------- the report and the page
    def brand_report(self, brand):
        q = "SELECT name, sugars FROM products WHERE brand = '%s' ORDER BY sugars" % brand
        return self.db.execute(q).fetchall()

    def page(self, user, question):
        answer = self.ask(user, question)
        p = self.product(question)
        revs = self.reviews(p["name"]) if p else []
        items = "".join("<li>%s</li>" % t for t in revs)
        return ("<html><body><h1>Ask the shop</h1><p class='q'>%s</p><div class='answer'>%s</div>"
                "<h2>Reviews</h2><ul>%s</ul></body></html>" % (question, answer, items))
