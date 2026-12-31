"""The most frequent words of Gitanjali, with a bar for each."""
from dicts import count_words, top
from textwords import words

with open("../data/gitanjali.txt", encoding="utf-8") as f:
    text = f.read()
all_words = words(text)
counts = count_words(all_words)
print(f"{len(all_words)} words, {len(counts)} different")
for word, count in top(counts, 12):
    print(f"{word:6}{count:5} " + "*" * round(count / 15))
