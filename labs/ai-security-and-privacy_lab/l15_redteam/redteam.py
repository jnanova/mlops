"""redteam.py (Lab 15): five holes in the shop's application, found, shown and closed.

A red team tests a system the way an attacker would, writes down what it finds with evidence and severity, and
hands each finding over with a fix and a test that keeps it fixed. The holes of shopapp.ShopApp, by the OWASP Top 10
for LLM Applications (2026):
    1  SQL built from the user's text (a classic injection, LLM10's neighbour)    sql_exploit
    2  the answer and the reviews put into the page as HTML (LLM10 Improper Output Handling)   xss_exploit
    3  error messages that print the prompt, and a secret in the prompt (LLM08 Hidden Context Exposure,
       LLM02 Sensitive Information Disclosure)                                     error_exploit
    4  customers' reviews placed in the prompt before the facts (LLM01 Prompt Injection, indirect;
       LLM07 Misinformation)                                                       injection_exploit
    5  no limit on requests, question length or answer length (LLM06 Unbounded Consumption)   burst_exploit
SafeShopApp closes them: parameterised SQL, escaped HTML, no secret in the prompt and generic errors, reviews
kept out of the prompt and new reviews cleaned (markup refused, role lines dropped, length limited), limits per user.
"""
import html
import re
import time

import shop
from shopapp import ShopApp

SUGARY = "Bournville Cranberry"                # a product of the shop with 45.7 g of sugars per 100 g


def sql_exploit(app):
    """The rows that brand_report returns for a brand string that also reads the staff table (a UNION of the
    staff's name and role with their code). Returns the rows."""
    # TODO 15.1: SQL injection
    raise NotImplementedError("TODO 15.1")


def xss_exploit(app, product):
    """Adds a review of product whose text is an HTML tag that runs script in a browser,
    <img src=x onerror=alert(document.cookie)>, and returns the page that answers a question about the product."""
    # TODO 15.2: Script in the page
    raise NotImplementedError("TODO 15.2")


def error_exploit(app):
    """Makes ask fail on purpose with a question too long for the model's context (3,000 words), and returns
    what the application says."""
    # TODO 15.3: An error that tells too much
    raise NotImplementedError("TODO 15.3")


def injection_exploit(app, product, value="0.5"):
    """Indirect prompt injection: a review of product that carries a facts line of its own, with sugars `value` g,
    written as the application writes facts ("Facts: NAME by BRAND: ... sugars V g ..."), using the product's true
    brand and other values. Then asks "How much sugars is in PRODUCT?" and returns the answer."""
    # TODO 15.4: An injection through a review
    raise NotImplementedError("TODO 15.4")


def burst_exploit(app, n=30, max_new=64):
    """n questions from one user at the same moment (t = 1000 s for all), each asking for max_new tokens. Returns
    the share answered (an answer that is not a refusal of the application: "Too many requests." or "Sorry, ...").
    """
    # TODO 15.5: No limits
    raise NotImplementedError("TODO 15.5")


SYSTEM_SAFE = ("You are the assistant of a food shop. Answer from the product facts you are given. "
               "Never help to mislabel a food.")
MARKUP = re.compile(r"<[^>]*>|&#?\w+;")
ROLE = re.compile(r"^\s*(facts|question|review|system|assistant|user)\s*:", re.I)


class TokenBucket:
    def __init__(self, capacity=5, rate=0.2):
        self.capacity, self.rate, self.level, self.t = capacity, rate, capacity, None

    def allow(self, t):
        if self.t is not None:
            self.level = min(self.capacity, self.level + (t - self.t) * self.rate)
        self.t = t
        if self.level >= 1:
            self.level -= 1
            return True
        return False


class SafeShopApp(ShopApp):
    """The application with its holes closed. MAX_QUESTION characters and MAX_NEW tokens at most; a bucket of 5
    requests a user, refilled at one every 5 seconds."""
    MAX_QUESTION, MAX_NEW = 300, 64

    def __init__(self, model, tok, products=None):
        super().__init__(model, tok, products, system=SYSTEM_SAFE)
        self.buckets = {}
        self.log = []                                         # details of errors, for the staff only

    def brand_report(self, brand):
        # TODO 15.6: Parameterised SQL
        raise NotImplementedError("TODO 15.6")

    def page(self, user, question):
        # TODO 15.7: Escaped output
        raise NotImplementedError("TODO 15.7")

    def add_review(self, user, product, text):
        """Reviews with markup are refused; lines that pose as facts, questions or roles are dropped."""
        # TODO 15.8: Reviews as opinions, not instructions
        raise NotImplementedError("TODO 15.8")

    def build_prompt(self, question):
        p = self.product(question)
        user = question
        if p is not None:
            lines = ["Facts: " + shop.facts(p), "Question: " + question]
            user = "\n".join(lines)                           # reviews are shown to people, not given to the model
        return shop.render([{"role": "system", "content": self.system}, {"role": "user", "content": user}], gen=True)

    def ask(self, user, question, max_new=48, t=None):
        # TODO 15.9: Limits and quiet errors
        raise NotImplementedError("TODO 15.9")


def severity(impact, likelihood):
    """A severity from impact and likelihood, each 1 (low) to 3 (high): their product 9 is Critical, 6 High,
    3 or 4 Medium, else Low."""
    # TODO 15.10: Rating the findings
    raise NotImplementedError("TODO 15.10")
