"""The checks of Session 21. Run:  python3 check.py   or, for one step,  python3 check.py 21.3"""
import json
import os
import random
import sys
import tempfile

sys.path.insert(0, os.path.join("..", "common"))
from checker import close, equal, load, main, run, step, true

CARDS = [{"front": "Fe", "back": "iron", "asked": 4, "right": 4}, {"front": "जल", "back": "water", "asked": 0, "right": 0}]


@step("21.1", "store.py")
def load_cards():
    f = load("store").load_cards
    equal(len(f("elements.json")), 10, "the number of cards in elements.json")
    equal(f("no_such_file.json"), [], 'load_cards("no_such_file.json")')


@step("21.2", "store.py")
def save_cards():
    m = load("store")
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "c.json")
        m.save_cards(p, CARDS)
        with open(p, encoding="utf-8") as g:
            text = g.read()
        equal(json.loads(text), CARDS, "the cards in the file after save_cards")
        true("जल" in text, "letters such as जल should stand in the file as they are (ensure_ascii=False)")
        true(len(text.split("\n")) > 5, "the file should be indented, with every entry on a line of its own (indent=2)")


@step("21.3", "quiz.py")
def check_answer():
    f = load("quiz").check_answer
    card = {"front": "Fe", "back": "iron", "asked": 0, "right": 0}
    for answer, want, counts in [("iron", True, (1, 1)), (" Iron ", True, (2, 2)), ("tin", False, (3, 2)), ("", False, (4, 2))]:
        equal(f(card, answer), want, "check_answer(card, %r) for the card Fe, iron" % answer)
        equal((card["asked"], card["right"]), counts, "asked and right of the card after the answer %r" % answer)


@step("21.4", "quiz.py")
def weight():
    f = load("quiz").weight
    for asked, right, want in [(0, 0, 1), (4, 4, 0.2), (4, 0, 1), (3, 2, 0.5)]:
        close(f({"front": "", "back": "", "asked": asked, "right": right}), want, "the weight of a card with asked %d, right %d" % (asked, right))


@step("21.5", "quiz.py")
def choose():
    f = load("quiz").choose
    rng = random.Random(21)
    n = sum(f(CARDS, rng)["front"] == "Fe" for _ in range(6000))
    true(880 <= n <= 1120, "of two cards with the weights 0.2 and 1, the first came %d times in 6000 draws; about 1000 are expected" % n)


@step("21.6", "flashcards.py")
def read_arguments():
    f = load("flashcards").read_arguments
    old = sys.argv
    try:
        for args, want in [([], ("elements.json", 5, None)), (["my.json", "--number", "3", "--seed", "7"], ("my.json", 3, 7))]:
            sys.argv = ["flashcards.py"] + args
            got = f()
            equal((got.file, got.number, got.seed), want, "file, number and seed for the command line %s" % " ".join(sys.argv))
    finally:
        sys.argv = old


@step("21.7", "flashcards.py")
def program():
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "c.json")
        with open(p, "w", encoding="utf-8") as g:
            json.dump([{"front": "Fe", "back": "iron", "asked": 0, "right": 0}], g)
        run("flashcards.py", ["iron", "tin", "IRON"], [p, "--number", 3], shows=["Fe", "iron", "2 of 3"])
        with open(p, encoding="utf-8") as g:
            card = json.load(g)[0]
        equal((card["asked"], card["right"]), (3, 2), "asked and right in the file after three questions, two of them right")
        run("flashcards.py", [], [os.path.join(d, "none.json")], shows=["no cards"])


main()
