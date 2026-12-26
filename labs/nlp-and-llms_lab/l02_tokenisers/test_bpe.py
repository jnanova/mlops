"""Tests of bpe.py (Lab 2). Run: make test (or python3 test_bpe.py)."""
import collections
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, report  # noqa: E402
import bpe as B  # noqa: E402
import nlp  # noqa: E402

gpt2 = nlp.tokenizer("gpt2")
vocab, ranks = B.tables("gpt2")
samples = ["Hello world", "I'm  here,  ok?\n\n 3.14 ", "Maida, sugar (12.5%), E322(i).", "don't-stop!!",
           "\u0938\u094d\u0935\u0924\u0902\u0924\u094d\u0930\u0924\u093e \u0c24\u0c46\u0c32\u0c41\u0c17\u0c41",
           "tea \U0001F375 2,500 kcal", "   ", ""]

# 2.1
for s in samples:
    want = [p for p, _ in gpt2.pre_tokenizer.pre_tokenize_str(s)]
    got = ["".join(B.to_symbols(p)) for p in B.pretokenize(s)] if s else []
    check_eq(got, want, "the pieces of %r" % s)
check_eq("".join(B.pretokenize(samples[1])), samples[1], "the pieces join to the text")

# 2.2, 2.3
table = B.byte_alphabet()
check_eq(len(set(table.values())), 256, "256 different characters")
check(table[32] == "\u0120" and table[10] == "\u010a" and table[65] == "A" and table[173] == "\u0143",
      "space, newline, A and the soft hyphen")
check(all(c.isprintable() and not c.isspace() for c in table.values()), "all printable, none a space")
check_eq(B.to_symbols(" \u00e9"), ["\u0120", "\u00c3", "\u00a9"], "a space and e acute (two bytes)")

# 2.4
r = {("l", "o"): 0, ("lo", "w"): 1, ("e", "r"): 2, ("low", "er"): 3, ("w", "e"): 4}
check_eq(B.merge_word(list("lower"), r), ["lower"], "lower in four merges")
check_eq(B.merge_word(list("newer"), r), ["n", "e", "w", "er"], "e r (rank 2) goes before w e (rank 4)")
check_eq(B.merge_word(list("lolo"), r), ["lo", "lo"], "every occurrence of the pair at once")
check_eq(B.merge_word(["x"], r), ["x"], "one symbol")

# 2.5, 2.6
for s in samples:
    check_eq(B.encode(s, vocab, ranks), gpt2.encode(s).ids, "the ids of %r" % s)
check_eq(B.decode(gpt2.encode(samples[4]).ids, vocab), samples[4], "decode gives the text back")
cut = gpt2.encode("\u00e9").ids
check(len(cut) == 1 or B.decode(cut[:1], vocab).endswith("\ufffd"), "an id cut inside a character decodes to U+FFFD")

# 2.7: the merges of the tokenizers library's trainer on the same pieces
counts = collections.Counter({" low": 5, " lower": 2, " newest": 6, " widest": 3})
m = B.train_bpe(counts, 6)
check_eq(m, [("e", "s"), ("es", "t"), ("l", "o"), ("\u0120", "lo"), ("\u0120lo", "w"), ("e", "w")],
         "the six merges of the library's trainer (e s and s t are tied at 9: e is the older symbol)")
check_eq(B.train_bpe(collections.Counter({"ab": 1}), 10), [("a", "b")], "it stops when nothing is left to merge")
text = "the cat sat on the mat; the cat ate the rat. " * 3
pieces = collections.Counter(B.pretokenize(text))
check_eq(B.train_bpe(pieces, 3), [("a", "t"), ("h", "e"), ("t", "he")], "the first three merges of the sentence")

# 2.8
wv = {"un": 0, "##aff": 1, "##able": 2, "##a": 3, "a": 4, "[UNK]": 5}
check_eq(B.wordpiece("unaffable", wv), ["un", "##aff", "##able"], "the example of the BERT paper")
check_eq(B.wordpiece("unx", wv), ["[UNK]"], "a word that cannot be cut is [UNK] as a whole")
check_eq(B.wordpiece("a" * 101, wv), ["[UNK]"], "too long")
mb = nlp.tokenizer("mbert")
mv = mb.get_vocab()
for w in ["tokenisation", "\u0938\u094d\u0935\u0924\u0902\u0924\u094d\u0930\u0924\u093e", "Puttaparthi",
          "maltodextrin"]:
    check_eq(B.wordpiece(w, mv), mb.encode(w, add_special_tokens=False).tokens, "mBERT's pieces of %r" % w)

# 2.9
check_eq(B.fertility(gpt2, ["the", "cat"]), 1.0, "two common English words")
check(B.fertility(gpt2, ["\u0938\u094d\u0935\u0924\u0902\u0924\u094d\u0930\u0924\u093e"]) > 5,
      "a Hindi word takes many GPT-2 tokens")

report("test_bpe")
