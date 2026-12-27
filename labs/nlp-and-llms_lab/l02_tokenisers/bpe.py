"""bpe.py (Lab 2): the tokenisers of language models, written out: GPT-2's byte-level BPE and BERT's WordPiece.

    pretokenize(text)            GPT-2's first cut of a text into pieces: words with the space before them, numbers,
                                 runs of other marks, spaces
    byte_alphabet()              GPT-2's table {byte: character}: 256 printable characters, one for each byte
    to_symbols(piece)            the UTF-8 bytes of piece, each written as its character of byte_alphabet()
    merge_word(symbols, ranks)   apply the merges of ranks {(a, b): rank} to one piece, lowest rank first
    encode(text, vocab, ranks)   the token ids of text: pretokenize, to_symbols, merge_word, then vocab
    decode(ids, vocab)           the text of a list of ids
    train_bpe(counts, n_merges)  learn n_merges merges from a Counter of pieces: the most frequent pair each time
    wordpiece(word, vocab)       BERT's greedy longest-match-first cut of one word into vocab pieces ("##" inside)
    fertility(tok, words)        the mean number of tokens per word of a tokenizers.Tokenizer
Given:
    tables(name)                 (vocab, ranks) of the byte-level BPE tokeniser name of the course ("gpt2")
"""
import collections
import json
import os
import sys

import regex

# GPT-2's pattern (Radford and others, 2019): contractions, words, numbers, other marks, each with the one space
# that comes before it; then runs of space. \p{L} is any letter of any script, \p{N} any digit.
GPT2_SPLIT = regex.compile(r"""'s|'t|'re|'ve|'m|'ll|'d| ?\p{L}+| ?\p{N}+| ?[^\s\p{L}\p{N}]+|\s+(?!\S)|\s+""")


def pretokenize(text):
    """All the matches of GPT2_SPLIT in text, in order. Joined again they give text back."""
    # TODO 2.1: Pre-tokenising
    raise NotImplementedError("TODO 2.1")


def byte_alphabet():
    """GPT-2's table from each byte 0..255 to one printable character. The bytes that are printable already keep
    their own character: 33..126 ("!" to "~"), 161..172 and 174..255. The other 68 bytes (0..32, 127..160 and
    173), taken in increasing order, get the characters 256, 257, ... (chr(256 + k) for the k-th of them). So the
    space, byte 32, becomes chr(256 + 32) = "\u0120", and the newline, byte 10, chr(266) = "\u010a"."""
    # TODO 2.2: Bytes as characters
    raise NotImplementedError("TODO 2.2")


BYTE_CHAR = None


def to_symbols(piece):
    """The UTF-8 bytes of piece, each as its character of byte_alphabet(): a list of one-character strings."""
    global BYTE_CHAR
    if BYTE_CHAR is None:
        BYTE_CHAR = byte_alphabet()
    # TODO 2.3: A piece as symbols
    raise NotImplementedError("TODO 2.3")


def merge_word(symbols, ranks):
    """ranks: {(a, b): rank}, the merges learnt in training, 0 the first. Repeat: among the pairs of neighbours of
    symbols, find the one with the lowest rank; if no pair has a rank, stop; else join every occurrence of that
    pair, from left to right, into one symbol a + b. Return the list of symbols."""
    # TODO 2.4: Merging by rank
    raise NotImplementedError("TODO 2.4")


def encode(text, vocab, ranks):
    """The ids of text: for each piece of pretokenize(text), merge_word(to_symbols(piece), ranks), and each
    symbol's id in vocab {symbol: id}."""
    # TODO 2.5: Encoding
    raise NotImplementedError("TODO 2.5")


def decode(ids, vocab):
    """The text of ids: the symbols of the ids joined, each character turned back into its byte, and the bytes
    read as UTF-8 (errors="replace": a list of ids cut inside a character gives the sign U+FFFD there)."""
    # TODO 2.6: Decoding
    raise NotImplementedError("TODO 2.6")


def train_bpe(counts, n_merges):
    """counts: a Counter {piece: how often}, the pieces of pretokenize over a training text. Start with each piece
    as to_symbols(piece). Every symbol has a number, its place in the vocabulary: the 256 characters of
    byte_alphabet() sorted get 0 to 255, and each new symbol a + b the next number. Then n_merges times: count
    every pair of neighbouring symbols (a piece seen c times adds c to each of its pairs); take the most frequent
    pair, and among equals the one whose (number of a, number of b) is smallest; join it in every piece, give
    a + b the next number, and record the merge. Stop early when no piece has two symbols left. Return the list of
    merges [(a, b), ...], first learnt first. (This is the rule of the trainer of the tokenizers library.)"""
    # TODO 2.7: Learning the merges
    raise NotImplementedError("TODO 2.7")


def wordpiece(word, vocab, unk="[UNK]", max_chars=100):
    """BERT's WordPiece for one word (no spaces, already split from its punctuation). From the start of the word,
    take the longest prefix that is in vocab; then from where it ended, the longest piece that is in vocab
    written with "##" in front; and so on to the end. If at some point no piece fits, the whole word is [unk].
    A word longer than max_chars characters is [unk] too."""
    # TODO 2.8: WordPiece
    raise NotImplementedError("TODO 2.8")


def tables(name="gpt2"):
    """(vocab {symbol: id}, ranks {(a, b): rank}) read from the tokenizer.json of data/tokenizers/name."""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
    import nlp
    model = json.load(open(os.path.join(nlp.DATA, "tokenizers", name, "tokenizer.json"), encoding="utf-8"))["model"]
    merges = [tuple(m.split(" ")) if isinstance(m, str) else tuple(m) for m in model["merges"]]
    return model["vocab"], {m: r for r, m in enumerate(merges)}


def fertility(tok, words):
    """The mean number of tokens per word: tok.encode(w, add_special_tokens=False) for each word of the list."""
    # TODO 2.9: Fertility
    raise NotImplementedError("TODO 2.9")
