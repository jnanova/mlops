"""The checks of Session 24. Run:  python3 check.py   or, for one step,  python3 check.py 24.2"""
import os
import sys

sys.path.insert(0, os.path.join("..", "common"))
from checker import equal, load, main, raises, step

F = "library.py"
LOANS = [("Asha", "Gitanjali", 12), ("Ravi", "The Guide", None), ("Asha", "Panchatantra", 20), ("Kiran", "Malgudi Days", 20),
         ("Divya", "Malgudi Days", 31)]


@step("24.1", F)
def read_loans():
    loans = load("library").read_loans("loans.csv")
    equal(len(loans), 10, "the number of loans in loans.csv")
    equal(loans[0], ("Asha", "Gitanjali", 12), "the first loan")
    equal(loans[2], ("Meena", "The Guide", None), "the third loan, of a book that is still out")


@step("24.2", F)
def days_by_member():
    f = load("library").days_by_member
    equal(f(LOANS), {"Asha": 32, "Ravi": 0, "Kiran": 20, "Divya": 31}, "days_by_member(%s)" % LOANS)


@step("24.3", F)
def late():
    f = load("library").late
    equal(f(LOANS, 14), [LOANS[4], LOANS[2], LOANS[3]], "late(%s, 14)" % LOANS)
    equal(f(LOANS, 31), [], "late(..., 31)")


@step("24.4", F)
def waiting_list():
    w = load("library").WaitingList("The Guide")
    equal(len(w), 0, "len of a new waiting list")
    w.join("Asha")
    w.join("Ravi")
    raises(ValueError, w.join, "Asha")
    equal(len(w), 2, "len after two members and one refused")
    equal([w.next(), w.next(), w.next()], ["Asha", "Ravi", None], "three calls of next")
    w.join("Asha")
    equal(len(w), 1, "len after Asha has joined again")


main()
