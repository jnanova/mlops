"""Tests of text.py (Lab 1). Run: make test (or python3 test_text.py)."""
import collections
import os
import sys
import unicodedata

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, report  # noqa: E402
import text as T  # noqa: E402

# 1.1, 1.2
check_eq(T.codepoints("a\u0915\u093c"), [("a", "U+0061", "LATIN SMALL LETTER A", "Ll"),
                                        ("\u0915", "U+0915", "DEVANAGARI LETTER KA", "Lo"),
                                        ("\u093c", "U+093C", "DEVANAGARI SIGN NUKTA", "Mn")], "code points")
check_eq(T.codepoints("\U0001F600")[0][1], "U+1F600", "five hex digits when the number needs them")
check_eq(T.codepoints("\u200d")[0][2:], ("ZERO WIDTH JOINER", "Cf"), "the zero width joiner")
check_eq(T.utf8_lengths("a\u00e9\u0c24\U0001F600"), [1, 2, 3, 4], "1 to 4 bytes")
check_eq(sum(T.utf8_lengths("\u0c24\u0c46\u0c32\u0c41\u0c17\u0c41")), 18, "a Telugu word of 6 code points is 18 bytes")

# 1.3
check_eq(T.aksharas("\u0915\u094d\u0937\u0924\u094d\u0930\u093f\u092f"),
         ["\u0915\u094d\u0937", "\u0924\u094d\u0930\u093f", "\u092f"], "a Devanagari conjunct")
check_eq(T.aksharas("\u0c24\u0c46\u0c32\u0c41\u0c17\u0c41"), ["\u0c24\u0c46", "\u0c32\u0c41", "\u0c17\u0c41"],
         "Telugu: a consonant and its vowel sign")
check_eq(T.aksharas("\u0c38\u0c4d\u0c35\u0c24\u0c02\u0c24\u0c4d\u0c30"),
         ["\u0c38\u0c4d\u0c35", "\u0c24\u0c02", "\u0c24\u0c4d\u0c30"], "Telugu conjuncts and anusvara")
check_eq(T.aksharas("\u0ca8\u0ccd\u0ca8"), ["\u0ca8\u0ccd", "\u0ca8"],
         "Kannada: Unicode does not join across the virama")
check_eq(T.aksharas("\u0d28\u0d4d\u200d"), ["\u0d28\u0d4d\u200d"], "a chillu written with ZWJ is one akshara")
check_eq(T.aksharas("\u0915\u094d\u200d\u0937"), ["\u0915\u094d\u200d\u0937"], "virama, ZWJ, consonant: one akshara")
check_eq(T.aksharas("\u0905\u0906"), ["\u0905", "\u0906"], "two vowel letters")
check_eq(T.aksharas("rice"), ["r", "i", "c", "e"], "English letters are one each")
check_eq(T.aksharas(""), [], "nothing in, nothing out")

# 1.4
check_eq(T.normalise("cafe\u0301", "NFC"), "caf\u00e9", "NFC composes e and the acute accent")
check_eq(len(T.normalise("caf\u00e9", "NFD")), 5, "NFD takes them apart")
check_eq(T.normalise("\u0958", "NFC"), "\u0915\u093c", "QA with nukta is not composed again (an exclusion)")
check_eq(T.normalise("\ufb01ne  \u2460\t2", "NFKC"), "fine 1 2", "NFKC folds the ligature and the circled one")
check_eq(T.normalise("  a \n\n b  "), "a b", "spaces collapsed, ends stripped")

# 1.5
check_eq(T.tokenize("Don't pay Rs. 2,500 (3.5%) for well-known e-mail!"),
         ["Don't", "pay", "Rs", ".", "2,500", "(", "3.5%", ")", "for", "well-known", "e-mail", "!"], "the tokens")
check_eq(T.tokenize("sugar\u2019s"), ["sugar\u2019s"], "a curly apostrophe inside a word")
check_eq(T.tokenize("  "), [], "no tokens in spaces")
check_eq(T.tokenize("a--b"), ["a", "-", "-", "b"], "a double hyphen is not inside a word")

# 1.6
para = 'Mr. Smith paid 2.5 rupees. He left! "Why?" she asked. G. K. Chesterton wrote it. (It sold.) The end.'
check_eq(T.sentences(para), ["Mr. Smith paid 2.5 rupees.", "He left!", '"Why?" she asked.',
                             "G. K. Chesterton wrote it.", "(It sold.)", "The end."], "the sentences")
check_eq(T.sentences("No full stop at the end"), ["No full stop at the end"], "one sentence")
check_eq(T.sentences("It costs Rs. 40, e.g. for 2 kg. Fine."), ["It costs Rs. 40, e.g. for 2 kg.", "Fine."],
         "Rs. and e.g. are abbreviations; the stop after kg ends the sentence")
check_eq(T.sentences(""), [], "no sentences in nothing")

# 1.7, 1.8
zipf = collections.Counter({"w%d" % r: round(100000 / r) for r in range(1, 3001)})
check(abs(T.zipf_slope(zipf) + 1) < 0.01, "an exact Zipf list has slope -1")
check(abs(T.zipf_slope(collections.Counter({"w%d" % r: round(1e6 / r ** 2) for r in range(1, 600)})) + 2) < 0.05,
      "and frequencies 1/r^2 give slope -2")
toks = []
for i in range(1, 64001):
    toks.append(str(i) if round(3 * i ** 0.5) > round(3 * (i - 1) ** 0.5) else "x")
K, beta = T.heaps_fit(toks)
check(abs(beta - 0.5) < 0.01 and abs(K - 3) < 0.1, "a text whose vocabulary grows as 3 sqrt(n): K = %.2f, beta = %.3f"
      % (K, beta))

# 1.9
check_eq(T.edit_distance("kitten", "sitting"), 3, "kitten and sitting")
check_eq(T.edit_distance("intention", "execution"), 5, "intention and execution")
check_eq(T.edit_distance("", "salt"), 4, "from nothing")
check_eq(T.edit_distance("salt", "salt"), 0, "the same")
check_eq(T.edit_distance(["a", "b"], ["b"]), 1, "it works on lists too")
check_eq(T.edit_distance("ab", "ba"), 2, "a swap is two edits")

# 1.10
c = collections.Counter({"sugar": 10, "salt": 8, "spice": 3, "super": 1, "malt": 8})
check_eq(T.correct("sugar", c), "sugar", "a known word is kept")
check_eq(T.correct("sugr", c), "sugar", "one edit away")
check_eq(T.correct("xalt", c), "malt", "a tie at distance 1 between equally frequent words: the first by the alphabet")
check_eq(T.correct("spuer", c), "super", "two edits")
check_eq(T.correct("pepperoni", c), "pepperoni", "nothing near: unchanged")
check(unicodedata.is_normalized("NFC", T.normalise("\u0915\u093c")), "normalise gives NFC text")

report("test_text")
