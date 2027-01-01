"""Trains the model on songs 1 to 90 of Gitanjali, writes sentences, and tests it on songs 91 to 103."""
import random

import bigrams

with open("../data/gitanjali.txt", encoding="utf-8") as f:
    songs = f.read().split("\n\n")
train = bigrams.sentences("\n".join(songs[:90]))
test = bigrams.sentences("\n".join(songs[90:]))
counts = bigrams.pair_counts(train)
print(f"{len(songs)} songs, {len(train)} sentences to learn from, {len(counts) - 1} different words")

for word in ["thy", "i", "my"]:
    after = counts[word]
    best = sorted(after, key=lambda b: (-after[b], b))[:4]
    print(f"after '{word}': " + ", ".join(f"{b} {bigrams.probability(counts, word, b):.3f}" for b in best))

print("\nFour sentences of the model:")
rng = random.Random(18)
for k in range(4):
    print("  " + " ".join(bigrams.generate(counts, rng, 14)))


def mean_perplexity(sentences):
    values = [bigrams.perplexity(counts, s, len(counts)) for s in sentences]
    return sum(values) / len(values)


mixed = []
for s in test:
    s = list(s)
    rng.shuffle(s)
    mixed.append(s)
print(f"\n{len(test)} new sentences: perplexity {mean_perplexity(test):.0f}")
print(f"the same words in random order: {mean_perplexity(mixed):.0f}")
