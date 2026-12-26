"""plot9.py: the results of Lab 9 as figures (given).

    out/aimd_phase.png   the windows of the two flows, round by round, for each rule (the plot of Chiu and Jain)
    out/rtt_queue.png    the RTT of the probes under load: a big queue alone, and with CoDel
"""
import csv
import os
import sys

sys.path.insert(0, "../common")
import labplot  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402


def rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def phase():
    fig, ax = plt.subplots(figsize=(5.6, 5.4))
    ax.plot([0, 100], [100, 0], color="0.5", linewidth=1)
    ax.plot([0, 100], [0, 100], color="0.5", linewidth=1, linestyle="--")
    ax.text(72, 30, "the link is full", color="0.35", rotation=-45)
    ax.text(68, 74, "equal shares", color="0.35", rotation=45)
    for i, (rule, style) in enumerate([("AIMD", "-"), ("AIAD", "--"), ("MIMD", ":")]):
        p = "out/aimd_%s.csv" % rule
        if os.path.exists(p):
            r = rows(p)[:200]
            ax.plot([float(x["w1"]) for x in r], [float(x["w2"]) for x in r], style, linewidth=1.1, label=rule,
                    color=labplot.PALETTE[i])
    ax.plot([5], [45], "ko")
    ax.text(1.0, 43, "start\n(5, 45)", va="top")
    ax.set_xlim(0, 100), ax.set_ylim(0, 100)
    ax.set_xlabel("window of flow 1"), ax.set_ylabel("window of flow 2")
    ax.set_title("Two flows on a link of 100: 200 rounds")
    ax.legend(loc="lower right")
    print("wrote", labplot.save(fig, "aimd_phase"))


def rtt():
    fig, ax = plt.subplots(figsize=(7.0, 3.8))
    for i, (name, label, style) in enumerate([("droptail_load", "a queue of 1000 frames", "-"),
                                              ("codel_load", "the same, with CoDel", "--")]):
        p = "out/rtt_%s.csv" % name
        if os.path.exists(p):
            r = [x for x in rows(p) if float(x["rtt_ms"]) >= 0]
            ax.plot([float(x["t_s"]) for x in r], [float(x["rtt_ms"]) for x in r], style, linewidth=1.1,
                    label=label, color=labplot.PALETTE[i])
    ax.axhline(20, color="0.5", linewidth=1, linestyle=":")
    ax.text(0.05, 18.5, "the path itself: 20 ms", color="0.35", va="top")
    ax.set_yscale("log")
    ticks = [15, 20, 30, 50, 100, 200, 300, 500]
    ax.set_yticks(ticks), ax.set_yticklabels([str(t) for t in ticks]), ax.minorticks_off()
    ax.set_ylim(14, 700)
    ax.set_xlabel("time since the probes began (s); a cubic flow is running")
    ax.set_ylabel("RTT of a probe (ms)")
    ax.set_title("10 Mbit/s, 10 ms each way: the delay a queue adds under load")
    ax.legend(loc="center right")
    print("wrote", labplot.save(fig, "rtt_queue"))


if __name__ == "__main__":
    labplot.setup()
    phase()
    rtt()
