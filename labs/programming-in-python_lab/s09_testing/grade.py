"""The grades of Session 3 as a function. It is right: do not change it. Your tests go into test_grade.py."""


def grade(mark):
    """The grade for a mark out of 100: A from 90, B from 75, C from 60, D from 40, and F below."""
    if mark >= 90:
        return "A"
    if mark >= 75:
        return "B"
    if mark >= 60:
        return "C"
    if mark >= 40:
        return "D"
    return "F"
