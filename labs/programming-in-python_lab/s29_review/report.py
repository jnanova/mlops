"""Prints a table of the players with the functions of cricket.py."""
import numpy as np

from cricket import average, read_scores, strike_rates

scores = read_scores("scores.csv")
names = sorted(scores)
runs = np.array([sum(i[0] for i in scores[n]) for n in names])
balls = np.array([sum(i[1] for i in scores[n]) for n in names])
rates = strike_rates(runs, balls)
print("player   innings  runs  average  runs for 100 balls")
for n, r, rate in zip(names, runs, rates):
    a = average(scores[n])
    print(f"{n:8} {len(scores[n]):7} {r:5}  {'-' if a is None else format(a, '.1f'):>7}  {rate:18.1f}")
