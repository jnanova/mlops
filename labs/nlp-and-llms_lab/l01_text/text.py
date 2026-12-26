"""text.py (Lab 1): text as the computer holds it, and the first counts of words.

    codepoints(s)                 [(character, "U+0915", Unicode name, category)] for each code point of s
    utf8_lengths(s)               the number of UTF-8 bytes of each code point of s
    aksharas(word)                a word of an Indian script cut into aksharas: the grapheme clusters a reader sees
    normalise(s, form)            s in the Unicode normal form NFC, NFD, NFKC or NFKD, with spaces collapsed
    tokenize(text)                English words, numbers and marks, by one regular expression
    sentences(text)               the sentences of a paragraph, by the full stops that end one
    zipf_slope(counts)            the slope of log frequency against log rank, ranks 10 to 10,000
    heaps_fit(tokens)             (K, beta) of V(n) = K n^beta, the number of word types among the first n tokens
    edit_distance(a, b)           the Levenshtein distance: insertions, deletions and substitutions, each 1
    correct(word, counts)         the known word nearest to word (distance, then frequency, then alphabet)
"""
import collections
import math
import re
import unicodedata

# The viramas that join two consonants into one akshara in Unicode's rules (UAX #29, rule GB9c): Devanagari,
# Bengali, Gujarati, Odia, Telugu and Malayalam. (In Gurmukhi, Tamil and Kannada a conjunct is two clusters.)
VIRAMAS = {"\u094d", "\u09cd", "\u0acd", "\u0b4d", "\u0c4d", "\u0d4d"}
ZWJ, ZWNJ = "\u200d", "\u200c"
ABBREVIATIONS = {"rs", "mr", "mrs", "ms", "dr", "st", "jr", "sr", "prof", "vs", "etc", "e.g", "i.e", "no", "vol", "fig"}


def codepoints(s):
    """For each code point of s: the character, its number written as "U+" and four or more hex digits in upper
    case, its Unicode name ("" if it has none) and its general category (unicodedata.category)."""
    # TODO 1.1: Code points
    raise NotImplementedError("TODO 1.1")


def utf8_lengths(s):
    """The number of bytes that UTF-8 uses for each code point of s (1 to 4)."""
    # TODO 1.2: UTF-8 lengths
    raise NotImplementedError("TODO 1.2")


def is_mark(c):
    return unicodedata.category(c).startswith("M")


def is_consonant(c):
    """A letter of an Indian script that is not a vowel: category Lo, and "LETTER" but not "VOWEL" in its name."""
    name = unicodedata.name(c, "")
    return unicodedata.category(c) == "Lo" and " LETTER " in name and "VOWEL" not in name


def aksharas(word):
    """Cut word into aksharas. A new akshara starts at each character, except that these join the akshara before
    them: (a) a combining mark (category M...: vowel signs, the virama, the nukta, anusvara) or ZWJ or ZWNJ; and
    (b) a consonant that follows one of the VIRAMAS, with only ZWJ or marks that are not viramas between them.
    "\u0915\u094d\u0937\u0924\u094d\u0930\u093f\u092f" (kshatriya) gives
    ["\u0915\u094d\u0937", "\u0924\u094d\u0930\u093f", "\u092f"]."""
    # TODO 1.3: Aksharas
    raise NotImplementedError("TODO 1.3")


def normalise(s, form="NFC"):
    """s in the normal form form (unicodedata.normalize), then every run of white space made one space and the
    ends stripped."""
    # TODO 1.4: Normal forms
    raise NotImplementedError("TODO 1.4")


TOKEN = re.compile(r"[A-Za-z]+(?:['\u2019-][A-Za-z]+)*|\d+(?:[.,]\d+)*%?|\S")


def tokenize(text):
    """All the matches of TOKEN in text: a word (letters, with inner apostrophes or hyphens: "don't",
    "well-known"), a number (with inner points or commas, and a per cent sign: "2,500", "3.5%"), or any other
    single character that is not a space."""
    # TODO 1.5: A tokeniser
    raise NotImplementedError("TODO 1.5")


def sentences(text):
    """Cut a paragraph into sentences. A sentence ends at ".", "!" or "?" (with any closing quotes or brackets
    after it) that is followed by white space and then a capital letter, a digit or an opening quote; but not at
    a full stop after an abbreviation of ABBREVIATIONS (compared in lower case, without the stop) or after a
    single capital letter (an initial, as in "G. K. Chesterton"). Return the sentences, stripped."""
    # TODO 1.6: Sentences
    raise NotImplementedError("TODO 1.6")


def zipf_slope(counts, lo=10, hi=10000):
    """counts: a Counter of words. Sort the frequencies, largest first; rank r = 1, 2, ...; fit a straight line
    to log10(frequency) against log10(rank) by least squares, using the ranks lo to hi (those that exist), and
    return its slope (Zipf's law says about -1)."""
    # TODO 1.7: Zipf's law
    raise NotImplementedError("TODO 1.7")


def heaps_fit(tokens, start=1000):
    """The number of types V(n) among the first n tokens, at n = start, 2 start, 4 start, ... (while n <= the
    number of tokens); fit log V = log K + beta log n by least squares (natural logarithms) and return
    (K, beta)."""
    # TODO 1.8: Heaps' law
    raise NotImplementedError("TODO 1.8")


def edit_distance(a, b):
    """The Levenshtein distance between the strings (or lists) a and b, by dynamic programming: D[i][j] is the
    distance between the first i items of a and the first j of b; D[i][0] = i, D[0][j] = j, and
    D[i][j] = min(D[i-1][j] + 1, D[i][j-1] + 1, D[i-1][j-1] + (0 if a[i-1] == b[j-1] else 1))."""
    # TODO 1.9: Edit distance
    raise NotImplementedError("TODO 1.9")


def correct(word, counts, max_dist=2):
    """A spelling corrector. counts: a Counter of known words. If word is known, return it. Otherwise, among the
    known words within max_dist edits, return the one with the smallest distance; on a tie the more frequent,
    then the first in alphabetical order. If none is that near, return word unchanged. (Skip a known word at once
    when its length differs from word's by more than max_dist: it cannot be near enough.)"""
    # TODO 1.10: A spelling corrector
    raise NotImplementedError("TODO 1.10")


def word_counts(words):
    return collections.Counter(words)
