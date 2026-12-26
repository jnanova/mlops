"""hmm.py (Lab 7): part-of-speech tags with a hidden Markov model: counting, the Viterbi algorithm and the forward
algorithm, measured on English and Telugu treebanks; and a first look at the dependency trees of the same files.

    read_conllu(path)             the sentences of a CoNLL-U file: lists of (form, upos, head)
    signature(word)               the class that stands in for a word never seen in training
    HMM.train(sents, alpha, min_count)   transition and emission probabilities, add-alpha, as logs
    HMM.emit(word)                the log emission probabilities of a word for every tag
    viterbi(hmm, words)           the most probable tag sequence
    forward(hmm, words)           log P(words): the sum over all tag sequences
    accuracy(gold, pred, known)   the share right: of all tokens, of tokens seen in training, of the others
    is_projective(heads)          whether no two arcs of a dependency tree cross
"""
import gzip
import math

import numpy as np

START, END = "<s>", "</s>"


def read_conllu(path):
    """The sentences of a CoNLL-U file (gzipped if the name ends in .gz). A sentence is a list of
    (form, upos, head) for each line whose first field is a whole number: lines starting with "#" are comments,
    ids such as "3-4" (a word written as one with the next) and "5.1" (an empty node) are skipped, and a blank line
    ends a sentence. head is an int: 0 for the root."""
    # TODO 7.1: Reading a treebank
    raise NotImplementedError("TODO 7.1")


def signature(word):
    """A class for a word not in the vocabulary: "<num>" if it holds a digit; else "<cap>" if its first character
    is an upper-case letter; else "<-ing>", "<-ed>", "<-ly>", "<-s>" for those English endings (checked in that
    order, on the lower-cased word, for words of more than 3 characters); else "<hyph>" if it holds a hyphen; else
    "<unk>"."""
    # TODO 7.2: Signatures of unknown words
    raise NotImplementedError("TODO 7.2")


class HMM:
    """tags: the tags seen in training, sorted; vocab: the words kept, sorted, then the signatures;
    trans[i, j] = log P(tag j | previous i), with START as row len(tags) and END as column len(tags);
    emis[j, w] = log P(word w | tag j)."""

    SIGNATURES = ["<num>", "<cap>", "<-ing>", "<-ed>", "<-ly>", "<-s>", "<hyph>", "<unk>"]

    def train(self, sents, alpha=0.1, min_count=2):
        """Words seen fewer than min_count times in sents become their signature; the vocabulary is the other
        words, sorted, followed by the 8 SIGNATURES. Count tag bigrams (with START before the first tag and END
        after the last) and (tag, word) pairs. Then add alpha to every count: trans[i, j] = log((n_ij + alpha) /
        (n_i + alpha (T + 1))) over the T tags and END; emis[j, w] = log((n_jw + alpha) / (n_j + alpha V)) over
        the V entries of the vocabulary. Returns self."""
        # TODO 7.3: Training by counting
        raise NotImplementedError("TODO 7.3")

    def known(self, word):
        return word in self.wi and word not in self.SIGNATURES

    def emit(self, word):
        """The column of emis for word: its own if it is in the vocabulary, else its signature's."""
        return self.emis[:, self.wi[word] if self.known(word) else self.wi[signature(word)]]


def viterbi(hmm, words):
    """The most probable tag sequence for words. v[0, j] = trans[START, j] + emit(w_0)[j];
    v[t, j] = max_i (v[t-1, i] + trans[i, j]) + emit(w_t)[j], remembering the best i; the last tag maximises
    v[n-1, i] + trans[i, END]; then follow the back pointers. Return the list of tag names (ties: the lower tag
    number, as np.argmax gives)."""
    # TODO 7.4: The Viterbi algorithm
    raise NotImplementedError("TODO 7.4")


def logsumexp(x, axis=None):
    m = np.max(x, axis=axis, keepdims=True)
    return np.squeeze(m + np.log(np.sum(np.exp(x - m), axis=axis, keepdims=True)), axis=axis)


def forward(hmm, words):
    """log P(words) under the model: like viterbi with each max replaced by a log-sum-exp (logsumexp above),
    ending with the transition to END."""
    # TODO 7.5: The forward algorithm
    raise NotImplementedError("TODO 7.5")


def accuracy(gold, pred, known):
    """gold, pred: lists of tags; known: a list of booleans (the word was in the vocabulary). Returns (accuracy on
    all tokens, on the known ones, on the others); nan for a part with no tokens."""
    # TODO 7.6: Accuracy, known and unknown
    raise NotImplementedError("TODO 7.6")


def is_projective(heads):
    """heads[i] is the head of word i + 1 (words are numbered from 1; 0 is the root). The tree is projective if no
    two arcs cross: arcs (a, b) and (c, d), each written with its smaller end first, cross when
    a < c < b < d."""
    # TODO 7.7: Crossing arcs
    raise NotImplementedError("TODO 7.7")
