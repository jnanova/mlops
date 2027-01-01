"""The checks of Session 6. Run:  python3 check.py   or, for one step,  python3 check.py 6.4"""
import os
import sys

sys.path.insert(0, os.path.join("..", "common"))
from checker import main, run, step


@step("6.1", "date.py")
def date():
    run("date.py", ["2026-12-30"], shows=["30/12/2026"], hides=["2026-", "-30"])
    run("date.py", ["1947-08-15"], shows=["15/08/1947"])


@step("6.2", "vowels.py")
def vowels():
    for text, n in [("Artificial Intelligence", 10), ("rhythm", 0), ("AEIOU", 5), ("", 0)]:
        run("vowels.py", [text], shows=[n])


@step("6.3", "palindrome.py")
def palindrome():
    for text in ("level", "Never odd or even", "Madam, I'm Adam", "a"):
        run("palindrome.py", [text], shows=["palindrome"], hides=["not a palindrome"])
    for text in ("levels", "python", "ab"):
        run("palindrome.py", [text], shows=["not a palindrome"])


@step("6.4", "caesar.py")
def caesar():
    run("caesar.py", ["python", 3], shows=["sbwkrq"])
    run("caesar.py", ["xyz, abc!", 3], shows=["abc, def!"])
    run("caesar.py", ["sbwkrq", -3], shows=["python"])
    run("caesar.py", ["Hello World", 26], shows=["hello world"])


@step("6.5", "initials.py")
def initials():
    for name, short in [("Chandrasekhara Venkata Raman", "C. V. Raman"), ("srinivasa ramanujan", "S. Ramanujan"),
                        ("Homi Jehangir Bhabha", "H. J. Bhabha"), ("Panini", "Panini")]:
        run("initials.py", [name], shows=[short])


@step("6.6", "runs.py")
def runs():
    for text, code in [("aaabccd", "a3b1c2d1"), ("zzzzzzzzzzzz", "z12"), ("ab", "a1b1"), ("a", "a1")]:
        run("runs.py", [text], shows=[code])


@step("6.7", "letters.py")
def letters():
    run("letters.py", ["A₹अ"], shows=["A 65 1", "₹ 8377 3", "अ 2309 3", "3", "7"])
    run("letters.py", ["é"], shows=["é 233 2", "1", "2"])


main()
