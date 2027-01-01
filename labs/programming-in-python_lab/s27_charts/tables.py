"""The numbers for the charts, taken from the files of the folder data with the methods of the earlier sessions."""
import csv
import re
from collections import Counter

import numpy as np

COMMON = set("""a all am an and are as at be but by for from has have he her him his i in into is it its let like my me not of
on or s that the their them they thou thy thee to was we when who with you your o this there where which our us""".split())


def monthly_means(path, city):
    """The mean highest temperature of each month, for one city."""
    groups = {}
    with open(path, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if row["city"] == city and row["tmax"] != "":
                month = int(row["date"][5:7])
                if month not in groups:
                    groups[month] = []
                groups[month].append(float(row["tmax"]))
    return [sum(groups[m]) / len(groups[m]) for m in range(1, 13)]


def frequent_words(path, n):
    """The n most frequent words of a text, without the small common words, and their counts."""
    with open(path, encoding="utf-8") as f:
        words = re.findall("[a-z']+", f.read().lower())
    top = Counter(w for w in words if w not in COMMON).most_common(n)
    return [w for w, _ in top], [c for _, c in top]


def petals(path):
    """The petal lengths, the petal widths and the species of the iris flowers, as three arrays."""
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    return (np.array([float(r["petal_length"]) for r in rows]), np.array([float(r["petal_width"]) for r in rows]),
            np.array([r["species"] for r in rows]))
