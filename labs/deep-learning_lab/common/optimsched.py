"""optimsched.py: the warm-up and cosine schedule of Lab 6 (step 6.4), given from Lab 8 on.

    warmup_cosine(step, warmup, total)   the factor of the learning rate at a step: a line up to 1 over warmup
                                         steps, then half a cosine down to 0 at step total
"""
import math


def warmup_cosine(step, warmup, total):
    if step < warmup:
        return (step + 1) / warmup
    if step >= total:
        return 0.0
    return 0.5 * (1 + math.cos(math.pi * (step - warmup) / max(1, total - warmup)))
