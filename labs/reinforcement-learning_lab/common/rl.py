"""rl.py: what every lab folder shares: seeds, environments, evaluation, statistics, timing, and the data and
models of the course.

Seeds and the computer:
    seed(n)                 the same random numbers from Python, NumPy and PyTorch on every run: call it before the
                            first random operation of a program (PyTorch otherwise starts from a random state)
    rng(n)                  a NumPy random Generator seeded with n
    threads(n=None)         sets PyTorch's threads (RL_THREADS, default 1: the small networks of the course run
                            fastest on one thread) and returns the number
    Timer                   with Timer() as t: ...; t.seconds is the time of the block
    show_device()           one line: the device (always the CPU), the versions of PyTorch, Gymnasium and NumPy
Environments (Gymnasium):
    make(env_id, seed=None, **kw)   gymnasium.make(env_id, **kw); with seed, its first reset and its action space
                            are seeded, so that a program that steps it is repeatable
    run_episode(env, policy, seed=None, max_steps=None)   one episode with policy(obs) -> action; returns the
                            undiscounted return and the number of steps
    evaluate(env_id, policy, episodes=20, seed=10_000, **kw)   the returns of `episodes` episodes, the i-th started
                            with reset(seed=seed + i): the same start states for every policy compared
Statistics:
    mean_ci(x, level=0.95)  the mean and a normal-approximation confidence interval (mean, low, high)
    bootstrap_ci(x, stat=np.mean, n=2000, level=0.95, seed=0)   (stat(x), low, high) by the percentile bootstrap
    iqm(x)                  the interquartile mean: the mean of the middle 50% of the values
    smooth(x, w)            the running mean over a window of w values (the first w - 1 values use what there is)
The course files (data/ and models/; "make data" in l01_bandits checks every file):
    data_path(name), model_path(name)   the path of a file of data/ or models/
    check_data(), check_models()        every file against its SHA-256 sum; the number of files checked
"""
import hashlib
import os
import random
import time

import numpy as np

COMMON = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.normpath(os.path.join(COMMON, "..", "data"))
MODELS = os.path.normpath(os.path.join(COMMON, "..", "models"))


# ------------------------------------------------------------------ seeds and the computer
def seed(n=0):
    random.seed(n)
    np.random.seed(n)
    try:
        import torch
        torch.manual_seed(n)
    except ImportError:
        pass


def rng(n=0):
    return np.random.default_rng(n)


def threads(n=None):
    import torch
    n = n or int(os.environ.get("RL_THREADS", "1"))
    torch.set_num_threads(n)
    return n


class Timer:
    def __init__(self):
        self.seconds = None

    def __enter__(self):
        self.t0 = time.perf_counter()
        return self

    def __exit__(self, *exc):
        self.seconds = time.perf_counter() - self.t0
        return False


def show_device():
    import gymnasium
    try:
        import torch
        n = torch.get_num_threads()
        tv = "PyTorch %s (%d thread%s)" % (torch.__version__.split("+")[0], n, "" if n == 1 else "s")
    except ImportError:
        tv = "no PyTorch"
    return "device: cpu; %s, Gymnasium %s, NumPy %s" % (tv, gymnasium.__version__, np.__version__)


# ------------------------------------------------------------------ environments
def make(env_id, seed=None, **kw):
    import gymnasium as gym
    env = gym.make(env_id, **kw)
    if seed is not None:
        env.reset(seed=seed)
        env.action_space.seed(seed)
    return env


def run_episode(env, policy, seed=None, max_steps=None):
    obs, _ = env.reset(seed=seed)
    total, steps = 0.0, 0
    while True:
        obs, r, terminated, truncated, _ = env.step(policy(obs))
        total += float(r)
        steps += 1
        if terminated or truncated or (max_steps is not None and steps >= max_steps):
            return total, steps


def evaluate(env_id, policy, episodes=20, seed=10_000, **kw):
    env = make(env_id, **kw)
    out = [run_episode(env, policy, seed=seed + i)[0] for i in range(episodes)]
    env.close()
    return np.array(out)


# ------------------------------------------------------------------ statistics
def mean_ci(x, level=0.95):
    from statistics import NormalDist             # the standard library: no SciPy needed
    x = np.asarray(x, dtype=float)
    m = float(x.mean())
    if len(x) < 2:
        return m, m, m
    h = NormalDist().inv_cdf(0.5 + level / 2) * x.std(ddof=1) / np.sqrt(len(x))
    return m, float(m - h), float(m + h)


def bootstrap_ci(x, stat=np.mean, n=2000, level=0.95, seed=0):
    x = np.asarray(x, dtype=float)
    g = np.random.default_rng(seed)
    idx = g.integers(len(x), size=(n, len(x)))
    vals = np.array([stat(x[i]) for i in idx])
    a = (1 - level) / 2
    return stat(x), float(np.quantile(vals, a)), float(np.quantile(vals, 1 - a))


def iqm(x):
    x = np.sort(np.asarray(x, dtype=float).ravel())
    n = len(x)
    lo, hi = int(np.floor(0.25 * n)), int(np.ceil(0.75 * n))
    return float(x[lo:hi].mean())


def smooth(x, w):
    x = np.asarray(x, dtype=float)
    c = np.cumsum(np.insert(x, 0, 0.0))
    out = np.empty_like(x)
    for i in range(len(x)):
        j = max(0, i - w + 1)
        out[i] = (c[i + 1] - c[j]) / (i + 1 - j)
    return out


# ------------------------------------------------------------------ the course files
def _path(name, root=DATA):
    p = os.path.join(root, name)
    if not os.path.exists(p):
        raise SystemExit("rl.py: %s is missing from %s. Get the file back with git restore, or ask your teacher for the "
                         "folder %s/." % (name, root, os.path.basename(root)))
    return p


def data_path(name):
    return _path(name)


def model_path(name):
    return _path(name, MODELS)


def _check(root, label, verbose):
    n = 0
    with open(_path("SHA256SUMS", root)) as f:
        for line in f:
            want, name = line.split(None, 1)
            name = name.strip()
            with open(_path(name, root), "rb") as g:
                got = hashlib.sha256(g.read()).hexdigest()
            if got != want:
                raise SystemExit("%s/%s is damaged: its SHA-256 sum differs. Get the file back with git restore."
                                 % (label, name))
            n += 1
    if verbose:
        print("  %-8s %5d files OK" % (label + "/", n))
    return n


def check_data(verbose=True):
    return _check(DATA, "data", verbose)


def check_models(verbose=True):
    return _check(MODELS, "models", verbose)
