"""The checks of Session 1. Run:  python3 check.py   or, for one step,  python3 check.py 1.3"""
import os
import sys

sys.path.insert(0, os.path.join("..", "common"))
from checker import main, run, source, step, true


@step("1.1", "hello.py")
def hello():
    out = run("hello.py", shows=["Hello, Python."])
    true(len(out.strip().split("\n")) >= 2, "hello.py should print a second line, with a sentence of your own")


@step("1.2", "seconds.py")
def seconds():
    run("seconds.py", lines=["31536000"])
    true("31536000" not in source("seconds.py"), "write the product, and let Python work it out")


@step("1.3", "room.py")
def room():
    run("room.py", lines=["A room of 6 m by 4 m", "has an area, in square metres, of", "24"])


@step("1.4", "box.py")
def box():
    run("box.py", lines=["**********", "*        *", "*        *", "*        *", "**********"])


@step("1.5", "speed.py")
def speed():
    run("speed.py", shows=[80.0])


@step("1.6", "layer.py")
def layer():
    run("layer.py", shows=["100352", "128", "100480"])


@step("1.7", "layer.py")
def memory():
    run("layer.py", shows=["100480", 401.92])


main()
