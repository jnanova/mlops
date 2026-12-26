"""plot8.py: the samples of Lab 8 as a figure (given): the congestion window and the RTT over time, one line for
each log given, saved as out/tcp_cwnd_rtt.png.

    python3 plot8.py out/cubic.csv out/reno.csv out/bbr.csv
"""
import csv
import os
import sys

sys.path.insert(0, "../common")
import labplot  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402


def load(path):
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    return ([float(r["t_s"]) for r in rows], [int(r["cwnd"]) for r in rows], [float(r["rtt_ms"]) for r in rows])


def main(paths):
    labplot.setup()
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(7.0, 5.6), sharex=True)
    styles = ["-", "--", ":", "-."]
    for i, p in enumerate(paths):
        if not os.path.exists(p):
            continue
        t, cwnd, rtt = load(p)
        name = os.path.splitext(os.path.basename(p))[0]
        top.plot(t, cwnd, styles[i % 4], label=name, linewidth=1.3)
        bottom.plot(t, rtt, styles[i % 4], label=name, linewidth=1.3)
    top.set_ylabel("congestion window (segments)")
    bottom.set_ylabel("smoothed RTT (ms)")
    bottom.set_xlabel("time (s)")
    top.legend(loc="upper right")
    top.set_title("One TCP flow over 20 Mbit/s, 40 ms, a queue of 100 frames")
    print("wrote", labplot.save(fig, "tcp_cwnd_rtt"))


if __name__ == "__main__":
    main(sys.argv[1:])
