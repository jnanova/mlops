"""Finds a word in Stray Birds and writes the verses to a file. Run:  python3 search.py WORD"""
import sys

from textfiles import find_verses, read_verses, write_report

word = sys.argv[1]
verses = read_verses("../data/stray_birds.txt")
numbers = find_verses(verses, word)
# !r shows the word in quotes; the star hands every number of the list to print on its own
print(f"{word!r} is in {len(numbers)} of {len(verses)} verses:", *numbers)
name = f"{word}.txt"
write_report(name, verses, numbers)
print("written to", name)
