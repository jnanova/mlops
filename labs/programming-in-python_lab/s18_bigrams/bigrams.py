"""A small language model: which word follows which, counted in a text."""
import math

from textwords import words

START = "<s>"        # stands before the first word of every sentence
END = "</s>"         # stands after the last word


def sentences(text):
    """The sentences of a text, each as a list of words in small letters. A sentence ends at . ? or !"""
    for sign in "?!\n":
        text = text.replace(sign, ".")
    lists = [words(part) for part in text.split(".")]
    return [s for s in lists if s != []]


def tokens(sentence):
    """The words of a sentence with START before them and END after them, as a new list."""
    # TODO 18.1: Join three lists with +
    raise NotImplementedError("TODO 18.1")


def pair_counts(all_sentences):
    """counts[a][b] is how often the token b comes directly after the token a in the sentences (lists of words)."""
    # TODO 18.2: A dictionary of dictionaries: for every sentence, go over the pairs of neighbours in its tokens
    raise NotImplementedError("TODO 18.2")


def probability(counts, a, b):
    """The share of the cases in which a was followed by b; 0 if a never came."""
    # TODO 18.3: The count of the pair, divided by the sum of all counts after a
    raise NotImplementedError("TODO 18.3")


def most_likely(counts, a):
    """The token that came most often after a; the first in alphabetical order if several did."""
    # TODO 18.4: Use min over the tokens after a, with a key as in step 17.4
    raise NotImplementedError("TODO 18.4")


def draw(counts, a, u):
    """The token after a that belongs to the number u, 0 <= u < 1: the tokens after a, in alphabetical order, share the
    interval from 0 to 1, each with a piece as long as its probability."""
    # TODO 18.5: Add up the probabilities until the sum is larger than u
    raise NotImplementedError("TODO 18.5")


def generate(counts, rng, max_words=25):
    """A list of words: from START on, each token is drawn after the one before it, with u = rng.random(), until END
    is drawn or there are max_words words. START and END are not in the list."""
    # TODO 18.6: A loop with draw
    raise NotImplementedError("TODO 18.6")


def perplexity(counts, sentence, vocabulary):
    """How surprised the model is by a sentence: e to the power of the mean of -log(p) over its pairs of tokens, with
    p = (count of the pair + 1) / (count of the first token + vocabulary). The + 1 keeps p above 0."""
    # TODO 18.7: Add -math.log(p) for every pair; divide by the number of pairs; take math.exp
    raise NotImplementedError("TODO 18.7")
