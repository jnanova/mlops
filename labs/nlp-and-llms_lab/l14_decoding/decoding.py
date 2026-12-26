"""decoding.py (Lab 14): what turns a language model's scores into text: temperature, top-k, top-p and min-p, the
repetition penalty, sampling with a cache; scoring labels, calibration, decoding held to a list of allowed
answers, and examples in the prompt.

    temperature(scores, t)        scores / t
    top_k(scores, k)              all but the k highest scores set to -inf
    top_p(scores, p)              keep the most probable tokens until their probabilities reach p (nucleus)
    min_p(scores, m)              drop tokens less probable than m times the most probable one
    repetition_penalty(scores, prev, r)   make the tokens already in prev less likely
    sample(model, tok, prompt, ...)        text drawn token by token with these settings
    label_logprobs(model, tok, prompt, labels)   log P(label | prompt) of each label, summed over its tokens
    ece(conf, correct, bins)      expected calibration error
    Trie(sequences)               the allowed answers as a tree of token ids
    constrained_greedy(model, tok, prompt, trie)  greedy decoding that can only follow the trie
    few_shot(examples, query)     a prompt of k solved examples, then the question
"""
import torch

NEG = float("-inf")


def temperature(scores, t):
    """scores (B, V) divided by t (t > 0): below 1 sharpens the distribution, above 1 flattens it."""
    # TODO 14.1: Temperature
    raise NotImplementedError("TODO 14.1")


def top_k(scores, k):
    """Each row: every score below the row's k-th highest set to -inf (ties at the k-th all kept)."""
    # TODO 14.2: Top-k
    raise NotImplementedError("TODO 14.2")


def top_p(scores, p):
    """Nucleus filtering as the transformers library does it: sort each row's scores in increasing order, take
    the cumulative sum of their softmax, and set to -inf every token whose cumulative probability is <= 1 - p,
    always keeping the most probable token."""
    # TODO 14.3: Top-p
    raise NotImplementedError("TODO 14.3")


def min_p(scores, m):
    """Set to -inf every token whose probability is below m times the row's highest probability."""
    # TODO 14.4: Min-p
    raise NotImplementedError("TODO 14.4")


def repetition_penalty(scores, prev, r):
    """prev: (B, L) token ids already in the text. For each token in a row's prev, its score s becomes s / r if
    s > 0 and s * r otherwise (r > 1 makes it less likely either way). Returns a new tensor."""
    # TODO 14.5: The repetition penalty
    raise NotImplementedError("TODO 14.5")


@torch.no_grad()
def sample(model, tok, prompt, max_new=40, t=1.0, k=None, p=None, m=None, r=None, gen=None, stop=None):
    """Draw up to max_new tokens after prompt (a string; add_special_tokens=False), with the cache (model output's
    .cache passed back as cache=). At each step, on the last position's scores (float): the repetition penalty
    over all ids so far (if r), then temperature t, top_k (if k), top_p (if p), min_p (if m); then one draw from
    the softmax with torch.multinomial(..., generator=gen). Stop after the token stop (an id) if given. Return the
    new ids as a list."""
    # TODO 14.6: Sampling
    raise NotImplementedError("TODO 14.6")


@torch.no_grad()
def label_logprobs(model, tok, prompt, labels, suffix=""):
    """For each label: log P(label + suffix | prompt) = the sum over the label's tokens (prompt and label each
    tokenised with add_special_tokens=False, then joined) of the log softmax of the score that predicts it.
    Returns a tensor of len(labels)."""
    # TODO 14.7: Scoring the labels
    raise NotImplementedError("TODO 14.7")


def ece(conf, correct, bins=10):
    """Expected calibration error: cut [0, 1] into bins equal intervals (a confidence of exactly 1 goes in the
    last); ECE = sum over bins of (items in the bin / all items) * |mean confidence - accuracy| in the bin."""
    # TODO 14.8: Calibration
    raise NotImplementedError("TODO 14.8")


class Trie:
    """The allowed answers, each a list of token ids, as nested dicts: children[id] is the Trie after that token;
    end is True where an answer may stop."""

    def __init__(self, sequences=()):
        self.children, self.end = {}, False
        for s in sequences:
            node = self
            for t in s:
                node = node.children.setdefault(t, Trie())
            node.end = True


@torch.no_grad()
def constrained_greedy(model, tok, prompt, trie, stop):
    """Greedy decoding that can only follow trie: at each node, the scores of every token that is not a child (and
    not stop, if the node is an end) are set to -inf before the argmax; stop where the argmax is stop (or the node
    has no children). Returns the chosen ids without stop."""
    # TODO 14.9: Decoding held to the allowed answers
    raise NotImplementedError("TODO 14.9")


def few_shot(examples, query):
    """examples: (product text, food group) pairs; the prompt "Product: <text>\\nFood group: <group>\\n\\n" for each,
    then "Product: <query>\\nFood group:" (the answer follows, after a space)."""
    # TODO 14.10: Examples in the prompt
    raise NotImplementedError("TODO 14.10")
