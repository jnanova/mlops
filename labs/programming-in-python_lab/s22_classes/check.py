"""The checks of Session 22. Run:  python3 check.py   or, for one step,  python3 check.py 22.3"""
import os
import random
import statistics
import sys

sys.path.insert(0, os.path.join("..", "common"))
from checker import close, equal, load, main, raises, step, true


@step("22.1", "wallet.py")
def init():
    W = load("wallet").Wallet
    w = W("Asha", 250)
    equal((w.owner, w.balance, w.history), ("Asha", 250, []), 'owner, balance and history of Wallet("Asha", 250)')
    equal(W("Ravi").balance, 0, 'the balance of Wallet("Ravi")')
    true(W("A").history is not W("B").history, "every wallet needs a history of its own")


@step("22.2", "wallet.py")
def receive():
    w = load("wallet").Wallet("Asha", 250)
    w.receive(100)
    equal((w.balance, w.history), (350, [("in", 100)]), "balance and history after receive(100)")
    for wrong in (0, -5):
        raises(ValueError, w.receive, wrong)
    equal(w.balance, 350, "the balance after two refused amounts")


@step("22.3", "wallet.py")
def pay():
    w = load("wallet").Wallet("Asha", 250)
    w.pay(100)
    w.pay(150)
    equal((w.balance, w.history), (0, [("out", 100), ("out", 150)]), "balance and history after pay(100) and pay(150) from 250")
    for wrong in (1, 0, -5):
        raises(ValueError, w.pay, wrong)
    equal((w.balance, len(w.history)), (0, 2), "balance and length of the history after three refused payments")
    w = load("wallet").Wallet("Ravi", 5)
    w.pay(1)
    equal(w.balance, 4, "the balance after pay(1) from 5")


@step("22.4", "wallet.py")
def text():
    W = load("wallet").Wallet
    equal(repr(W("Asha", 250)), "Wallet('Asha', 250)", "repr of a wallet")
    equal(str([W("Ravi")]), "[Wallet('Ravi', 0)]", "a list with a wallet, as text")


@step("22.5", "wallet.py")
def send():
    W = load("wallet").Wallet
    a, b = W("Asha", 250), W("Ravi", 10)
    a.send(b, 200)
    equal((a.balance, b.balance), (50, 210), "the balances after a.send(b, 200) from 250 and 10")
    equal((a.history, b.history), ([("out", 200)], [("in", 200)]), "the histories")
    raises(ValueError, a.send, b, 51)
    equal((a.balance, b.balance), (50, 210), "the balances after a transfer that was refused")


@step("22.6", "running.py")
def add():
    s = load("running").RunningStats()
    for k, (x, mean, squares) in enumerate([(4, 4, 0), (8, 6, 8), (3, 5, 14), (2, 4.25, 20.75)], 1):
        s.add(x)
        equal(s.count, k, "count after %d numbers of 4, 8, 3, 2" % k)
        close([s.mean, s.squares], [mean, squares], "mean and squares after %d numbers of 4, 8, 3, 2" % k)


@step("22.7", "running.py")
def std():
    R = load("running").RunningStats
    raises(ValueError, R().std)
    rng = random.Random(22)
    s, xs = R(), []
    for _ in range(500):
        xs.append(rng.gauss(40, 3))
        s.add(xs[-1])
    close(s.mean, statistics.fmean(xs), "the mean of 500 numbers", tol=1e-9)
    close(s.std(), statistics.pstdev(xs), "the standard deviation of 500 numbers", tol=1e-9)


main()
