"""service.py (Lab 1): the target network behind a prediction service, as an attacker meets it.

A service hides the model and answers queries. What it answers, how often it lets a client ask and what it records
decide what an attacker can learn and do. The service of the course answers in one of three modes:

    "label"     the predicted class only
    "topk"      the k most likely classes with their probabilities
    "rounded"   all ten probabilities, rounded to a number of decimals

    softmax(logits)                       probabilities from logits, computed stably                       (given)
    answer(logits, mode, k=3, digits=2)   the answer of one query in the given mode
    TokenBucket(capacity, rate)           a rate limit: allow(t) is True if a query at time t may run
    Service(model, mode, ...)             query(client, x, t): checks the rate limit of the client, records the
                                          query in the log and returns the answer (or None if refused)
"""
import hashlib

import numpy as np
import torch


def softmax(logits):
    z = logits - logits.max(axis=-1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=-1, keepdims=True)


def answer(logits, mode, k=3, digits=2):
    """logits: a NumPy array of 10 numbers for one image. "label": the index of the largest logit, as an int.
    "topk": a list of k pairs (class, probability), most likely first, probabilities as Python floats. "rounded":
    the list of all 10 probabilities, each rounded to `digits` decimals."""
    # TODO 1.1: The answer of one query
    raise NotImplementedError("TODO 1.1")


class TokenBucket:
    """A bucket holds up to `capacity` tokens and gains `rate` tokens a second (never above capacity). A query
    takes one token; it is refused if the bucket has less than one. Time is given by the caller, in seconds, so
    that a test can replay it exactly. The bucket starts full."""

    def __init__(self, capacity, rate):
        self.capacity, self.rate = float(capacity), float(rate)
        self.tokens, self.last = float(capacity), None

    def allow(self, t):
        # TODO 1.2: The token bucket
        raise NotImplementedError("TODO 1.2")


class Service:
    """The model behind a service. mode, k and digits fix what it answers; capacity and rate fix each client's
    token bucket. log: one record per query, allowed or not: (t, client, the first 16 hex digits of the SHA-256 of
    the image's bytes as uint8, allowed). counts[client]: the number of queries that ran."""

    def __init__(self, model, mode="label", k=3, digits=2, capacity=100, rate=10):
        self.model, self.mode, self.k, self.digits = model, mode, k, digits
        self.capacity, self.rate = capacity, rate
        self.buckets, self.counts, self.log = {}, {}, []

    def query(self, client, x, t):
        """x: one image as a float tensor (1, 28, 28) in [0, 1]. Returns the answer, or None if the client's bucket
        refuses the query. Every query is logged; only queries that ran are counted."""
        # TODO 1.3: A query to the service
        raise NotImplementedError("TODO 1.3")
