"""The checks of Session 18. Run:  python3 check.py   or, for one step,  python3 check.py 18.2"""
import os
import random
import sys

sys.path.insert(0, os.path.join("..", "common"))
from checker import close, equal, load, main, step

F = "bigrams.py"
S = [["the", "sky", "is", "blue"], ["the", "sea", "is", "blue"], ["the", "sky", "is", "wide"]]
C = {"<s>": {"the": 3}, "the": {"sky": 2, "sea": 1}, "sky": {"is": 2}, "is": {"blue": 2, "wide": 1},
     "blue": {"</s>": 2}, "sea": {"is": 1}, "wide": {"</s>": 1}}


@step("18.1", F)
def tokens():
    f = load("bigrams").tokens
    s = ["we", "sing"]
    equal(f(s), ["<s>", "we", "sing", "</s>"], 'tokens(["we", "sing"])')
    equal(s, ["we", "sing"], "the sentence after the call")


@step("18.2", F)
def pair_counts():
    f = load("bigrams").pair_counts
    equal(f(S), C, "pair_counts of three sentences about the sky and the sea")


@step("18.3", F)
def probability():
    f = load("bigrams").probability
    for a, b, want in [("the", "sky", 2 / 3), ("the", "blue", 0), ("<s>", "the", 1), ("moon", "is", 0)]:
        close(f(C, a, b), want, "probability(counts, %r, %r)" % (a, b))


@step("18.4", F)
def most_likely():
    f = load("bigrams").most_likely
    equal(f(C, "the"), "sky", 'most_likely(counts, "the")')
    equal(f({"a": {"d": 1, "c": 2, "b": 2}}, "a"), "b", 'most_likely({"a": {"d": 1, "c": 2, "b": 2}}, "a")')


@step("18.5", F)
def draw():
    f = load("bigrams").draw
    for a, u, want in [("the", 0.0, "sea"), ("the", 0.3, "sea"), ("the", 0.4, "sky"), ("the", 0.999999, "sky"),
                       ("is", 0.6, "blue"), ("is", 0.7, "wide"), ("sea", 0.5, "is")]:
        equal(f(C, a, u), want, "draw(counts, %r, %s)" % (a, u))


@step("18.6", F)
def generate():
    f = load("bigrams").generate
    rng = random.Random(1)
    allowed = [s.split() for s in ("the sky is blue", "the sky is wide", "the sea is blue", "the sea is wide")]
    seen = []
    for _ in range(60):
        s = f(C, rng)
        equal(s in allowed, True, "one of the four possible sentences was expected, but generate gave %s; the test" % s)
        if s not in seen:
            seen.append(s)
    equal(len(seen), 4, "the number of different sentences in 60 calls of generate")
    equal(len(f({"<s>": {"la": 1}, "la": {"la": 1}}, rng, 7)), 7, "the number of words when END never comes and max_words is 7")


@step("18.7", F)
def perplexity():
    f = load("bigrams").perplexity
    close(f(C, ["the", "sky", "is", "blue"], 6), (4 / 9 * 3 / 9 * 3 / 8 * 3 / 9 * 3 / 8) ** (-1 / 5),
          'perplexity(counts, ["the", "sky", "is", "blue"], 6)')
    close(f({}, ["moon"], 6), 6, 'perplexity({}, ["moon"], 6)')


main()
