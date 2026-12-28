"""text_given.py: given. The solution of l01_text/text.py (Lab 1), for the sessions that come after it.
Do not edit: tools/make_common.py writes this file from the lab's solution."""

# text.py (Lab 1): text as the computer holds it, and the first counts of words.
#
#     codepoints(s)                 [(character, "U+0915", Unicode name, category)] for each code point of s
#     utf8_lengths(s)               the number of UTF-8 bytes of each code point of s
#     aksharas(word)                a word of an Indian script cut into aksharas: the grapheme clusters a reader sees
#     normalise(s, form)            s in the Unicode normal form NFC, NFD, NFKC or NFKD, with spaces collapsed
#     tokenize(text)                English words, numbers and marks, by one regular expression
#     sentences(text)               the sentences of a paragraph, by the full stops that end one
#     zipf_slope(counts)            the slope of log frequency against log rank, ranks 10 to 10,000
#     heaps_fit(tokens)             (K, beta) of V(n) = K n^beta, the number of word types among the first n tokens
#     edit_distance(a, b)           the Levenshtein distance: insertions, deletions and substitutions, each 1
#     correct(word, counts)         the known word nearest to word (distance, then frequency, then alphabet)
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
    return [(c, "U+%04X" % ord(c), unicodedata.name(c, ""), unicodedata.category(c)) for c in s]


def utf8_lengths(s):
    """The number of bytes that UTF-8 uses for each code point of s (1 to 4)."""
    return [len(c.encode("utf-8")) for c in s]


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
    out, i = [], 0
    while i < len(word):
        j = i + 1
        while j < len(word):
            c = word[j]
            if is_mark(c) or c in (ZWJ, ZWNJ):
                j += 1
                continue
            if is_consonant(c):
                k = j - 1
                while k > i and (word[k] == ZWJ or (is_mark(word[k]) and word[k] not in VIRAMAS)):
                    k -= 1
                if word[k] in VIRAMAS:
                    j += 1
                    continue
            break
        out.append(word[i:j])
        i = j
    return out


def normalise(s, form="NFC"):
    """s in the normal form form (unicodedata.normalize), then every run of white space made one space and the
    ends stripped."""
    return re.sub(r"\s+", " ", unicodedata.normalize(form, s)).strip()


TOKEN = re.compile(r"[A-Za-z]+(?:['\u2019-][A-Za-z]+)*|\d+(?:[.,]\d+)*%?|\S")


def tokenize(text):
    """All the matches of TOKEN in text: a word (letters, with inner apostrophes or hyphens: "don't",
    "well-known"), a number (with inner points or commas, and a per cent sign: "2,500", "3.5%"), or any other
    single character that is not a space."""
    return TOKEN.findall(text)


def sentences(text):
    """Cut a paragraph into sentences. A sentence ends at ".", "!" or "?" (with any closing quotes or brackets
    after it) that is followed by white space and then a capital letter, a digit or an opening quote; but not at
    a full stop after an abbreviation of ABBREVIATIONS (compared in lower case, without the stop) or after a
    single capital letter (an initial, as in "G. K. Chesterton"). Return the sentences, stripped."""
    out, start = [], 0
    for m in re.finditer(r"[.!?][\"')\]\u201d\u2019]*\s+(?=[A-Z0-9\"'(\u201c\u2018])", text):
        if text[m.start()] == ".":
            before = re.search(r"([A-Za-z.]+)$", text[start:m.start()])
            w = before.group(1) if before else ""
            if w.lower().rstrip(".") in ABBREVIATIONS or (len(w) == 1 and w.isupper()):
                continue
        out.append(text[start:m.end()].strip())
        start = m.end()
    if text[start:].strip():
        out.append(text[start:].strip())
    return out


def zipf_slope(counts, lo=10, hi=10000):
    """counts: a Counter of words. Sort the frequencies, largest first; rank r = 1, 2, ...; fit a straight line
    to log10(frequency) against log10(rank) by least squares, using the ranks lo to hi (those that exist), and
    return its slope (Zipf's law says about -1)."""
    f = sorted(counts.values(), reverse=True)
    pts = [(math.log10(r), math.log10(f[r - 1])) for r in range(lo, min(hi, len(f)) + 1)]
    n = len(pts)
    mx = sum(x for x, _ in pts) / n
    my = sum(y for _, y in pts) / n
    return sum((x - mx) * (y - my) for x, y in pts) / sum((x - mx) ** 2 for x, _ in pts)


def heaps_fit(tokens, start=1000):
    """The number of types V(n) among the first n tokens, at n = start, 2 start, 4 start, ... (while n <= the
    number of tokens); fit log V = log K + beta log n by least squares (natural logarithms) and return
    (K, beta)."""
    seen, pts, n_next = set(), [], start
    for i, t in enumerate(tokens, 1):
        seen.add(t)
        if i == n_next:
            pts.append((math.log(i), math.log(len(seen))))
            n_next *= 2
    m = len(pts)
    mx = sum(x for x, _ in pts) / m
    my = sum(y for _, y in pts) / m
    beta = sum((x - mx) * (y - my) for x, y in pts) / sum((x - mx) ** 2 for x, _ in pts)
    return math.exp(my - beta * mx), beta


def edit_distance(a, b):
    """The Levenshtein distance between the strings (or lists) a and b, by dynamic programming: D[i][j] is the
    distance between the first i items of a and the first j of b; D[i][0] = i, D[0][j] = j, and
    D[i][j] = min(D[i-1][j] + 1, D[i][j-1] + 1, D[i-1][j-1] + (0 if a[i-1] == b[j-1] else 1))."""
    prev = list(range(len(b) + 1))
    for i in range(1, len(a) + 1):
        cur = [i] + [0] * len(b)
        for j in range(1, len(b) + 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] != b[j - 1]))
        prev = cur
    return prev[-1]


def correct(word, counts, max_dist=2):
    """A spelling corrector. counts: a Counter of known words. If word is known, return it. Otherwise, among the
    known words within max_dist edits, return the one with the smallest distance; on a tie the more frequent,
    then the first in alphabetical order. If none is that near, return word unchanged. (Skip a known word at once
    when its length differs from word's by more than max_dist: it cannot be near enough.)"""
    if word in counts:
        return word
    best = None
    for w, c in counts.items():
        if abs(len(w) - len(word)) > max_dist:
            continue
        d = edit_distance(word, w)
        if d <= max_dist:
            key = (d, -c, w)
            if best is None or key < best:
                best = key
    return best[2] if best else word


def word_counts(words):
    return collections.Counter(words)
