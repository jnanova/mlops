"""The checks of Session 19. Run:  python3 check.py   or, for one step,  python3 check.py 19.3"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join("..", "common"))
from checker import equal, load, main, step

F = "textfiles.py"
VERSES = "../data/stray_birds.txt"
LOG = "../data/training_log.txt"


def in_folder(files, work):
    """Calls work(folder) with a new folder that holds the files (name: text)."""
    with tempfile.TemporaryDirectory() as d:
        for name, text in files.items():
            with open(os.path.join(d, name), "w", encoding="utf-8", newline="") as f:
                f.write(text)
        work(d)


@step("19.1", F)
def read_lines():
    f = load("textfiles").read_lines

    def work(d):
        equal(f(os.path.join(d, "a.txt")), ["one", "", "  दो  three", "four"], "the lines of a file with 4 lines")
        equal(f(os.path.join(d, "b.txt")), [], "the lines of an empty file")
    in_folder({"a.txt": "one\n\n  दो  three\nfour", "b.txt": ""}, work)
    equal(len(f(VERSES)), 326, "the number of lines of stray_birds.txt")


@step("19.2", F)
def read_verses():
    v = load("textfiles").read_verses(VERSES)
    equal(len(v), 326, "the number of verses")
    equal(v[4], "It is the tears of the earth that keep her smiles in bloom.", "verse 4")


@step("19.3", F)
def find_verses():
    f = load("textfiles").find_verses
    v = {7: "The star shines.", 2: "Stars, and a STAR!", 5: "They start."}
    equal(f(v, "star"), [2, 7], 'find_verses(%s, "star")' % v)
    equal(f(v, "Star"), [2, 7], 'find_verses(%s, "Star")' % v)
    equal(f(v, "moon"), [], 'find_verses(%s, "moon")' % v)


@step("19.4", F)
def write_report():
    f = load("textfiles").write_report
    v = {1: "One.", 2: "Two — two.", 3: "Three."}

    def work(d):
        p = os.path.join(d, "r.txt")
        for numbers, want in [([3, 2], "3. Three.\n2. Two — two.\n"), ([1], "1. One.\n")]:
            f(p, v, numbers)
            with open(p, encoding="utf-8") as g:
                equal(g.read(), want, "the text of the report for the numbers %s" % numbers)
    in_folder({}, work)


@step("19.5", F)
def read_log():
    rows = load("textfiles").read_log(LOG)
    equal(len(rows), 20, "the number of epochs in training_log.txt")
    equal(rows[0], {"epoch": 1, "loss": 0.8536, "accuracy": 0.9027, "test_accuracy": 0.8451}, "the first row")
    equal(type(rows[0]["epoch"]), int, "the type of rows[0]['epoch']")


@step("19.6", F)
def best_epoch():
    m = load("textfiles")
    rows = [{"epoch": 1, "test_accuracy": 0.7}, {"epoch": 2, "test_accuracy": 0.9}, {"epoch": 3, "test_accuracy": 0.9}]
    equal(m.best_epoch(rows), 2, "best_epoch(%s)" % rows)


@step("19.7", F)
def text_files():
    f = load("textfiles").text_files

    def work(d):
        equal(f(d), [("a.txt", 2), ("b.txt", 1)], "the .txt files of a folder with b.txt, a.txt and c.csv")
    in_folder({"b.txt": "1\n", "a.txt": "1\n2\n", "c.csv": "x\n"}, work)


main()
