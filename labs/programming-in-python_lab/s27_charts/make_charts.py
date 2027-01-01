"""Draws the five charts and saves them as PNG files in the folder charts."""
from pathlib import Path

import numpy as np

import charts
import tables

folder = Path("charts")
folder.mkdir(exist_ok=True)
rng = np.random.default_rng(1)
months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def save(fig, name):
    fig.savefig(folder / f"{name}.png", dpi=200)
    print(f"written: {folder.name}/{name}.png")


cities = ["New Delhi", "Bengaluru", "Thiruvananthapuram"]
save(charts.temperature_chart(months, {c: tables.monthly_means("../data/weather_2022.csv", c) for c in cities}), "temperatures")
save(charts.word_chart(*tables.frequent_words("../data/stray_birds.txt", 10)), "words")
save(charts.dice_chart(charts.dice_sums(10_000, rng)), "dice")
save(charts.flower_chart(*tables.petals("../data/iris.csv")), "flowers")
save(charts.walk_chart([charts.random_walk(400, rng) for _ in range(8)]), "walks")
for steps in (100, 400, 1600):
    d = charts.typical_distance(steps, 2000, rng)
    print(f"{steps:5} steps: typical distance {d:.1f}, square root of the steps {steps ** 0.5:.1f}")
