"""words(text): the words of a text in small letters, without punctuation. This file is right; you only use it."""


def words(text):
    """A list of the words of text, in small letters. Signs that are not letters separate words, but an apostrophe
    inside a word belongs to it: "Don't stop!" gives ["don't", "stop"]."""
    kept = ""
    for ch in text.lower().replace("\u2019", "'"):
        if ch.isalpha() or ch == "'":
            kept = kept + ch
        else:
            kept = kept + " "
    result = []
    for w in kept.split():
        w = w.strip("'")
        if w != "":
            result.append(w)
    return result
