"""dl.py: what every lab folder shares: the data of the course, the device, seeds and timing.

The data (data/ of the lab files, checked by "make data" in l01_tensors):
    fashion(split)          Fashion-MNIST as (images, labels): uint8 tensor N x 28 x 28 and int64 tensor N.
                            split "train" (the first 50,000 training images), "val" (the last 10,000 training
                            images) or "test" (the 10,000 test images)
    FASHION_CLASSES         the names of the ten classes, in the order of their labels 0 to 9
    food()                  the food data set: packaged foods sold in India (Open Food Facts), one row per product,
                            as a DataFrame (code, product_name, food_group, nova_group, the seven NUTRIENTS,
                            ingredients, ingredients_raw, split)
    food_split(df, split)   the rows of df in "train", "val" or "test" (the locked test set of the earlier courses:
                            CRC-32 of the barcode, remainder 0 on 5; validation: remainder 1)
    NUTRIENTS               the seven nutrients, grams per 100 g
The computer:
    device()                torch.device("cuda") when a GPU is there, else "cpu"; the environment variable
                            DL_DEVICE (cpu or cuda) chooses for you
    seed(n)                 the same random numbers from Python, NumPy and PyTorch on every run
    sync(dev)               waits until the GPU has finished its queued work (nothing on a CPU): call it before
                            reading a clock
    Timer                   with Timer(dev) as t: ...; t.seconds is the time of the block, synchronised
    count_params(model)     the number of numbers the model learns
    show_device()           one line: the device, PyTorch's version and, on a CPU, the number of threads
"""
import gzip
import hashlib
import os
import random
import struct
import time

import numpy as np

COMMON = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.normpath(os.path.join(COMMON, "..", "data"))
NUTRIENTS = ["fat", "saturated_fat", "carbohydrates", "sugars", "fibre", "protein", "salt"]
FASHION_CLASSES = ["T-shirt/top", "Trouser", "Pullover", "Dress", "Coat", "Sandal", "Shirt", "Sneaker", "Bag",
                   "Ankle boot"]
_FASHION_FILES = {"train": ("train-images-idx3-ubyte.gz", "train-labels-idx1-ubyte.gz"),
                  "test": ("t10k-images-idx3-ubyte.gz", "t10k-labels-idx1-ubyte.gz")}
_cache = {}


def _path(name):
    p = os.path.join(DATA, name)
    if not os.path.exists(p):
        raise SystemExit("dl.py: %s is missing from %s. Get the file back with git restore, or ask your teacher for the "
                         "folder data/." % (name, DATA))
    return p


def _idx(name):
    with gzip.open(_path(name), "rb") as f:
        raw = f.read()
    magic, = struct.unpack(">I", raw[:4])
    ndim = magic & 0xFF
    dims = struct.unpack(">" + "I" * ndim, raw[4:4 + 4 * ndim])
    return np.frombuffer(raw, dtype=np.uint8, offset=4 + 4 * ndim).reshape(dims)


def fashion(split="train"):
    import torch
    if split not in ("train", "val", "test"):
        raise ValueError("split is train, val or test, not %r" % (split,))
    src = "test" if split == "test" else "train"
    if src not in _cache:
        xi, yi = _FASHION_FILES[src]
        _cache[src] = (torch.from_numpy(_idx(xi).copy()), torch.from_numpy(_idx(yi).astype(np.int64)))
    x, y = _cache[src]
    if split == "train":
        return x[:50000], y[:50000]
    if split == "val":
        return x[50000:], y[50000:]
    return x, y


def food():
    import pandas as pd
    df = pd.read_csv(_path("food.csv.gz"), dtype={"code": str, "nova_group": "Int8"})
    return df


def food_split(df, split):
    if split not in ("train", "val", "test"):
        raise ValueError("split is train, val or test, not %r" % (split,))
    return df[df["split"] == split].reset_index(drop=True)


def check_data(verbose=True):
    """Checks every file of data/ against SHA256SUMS; returns the number of files checked."""
    n = 0
    with open(_path("SHA256SUMS")) as f:
        for line in f:
            want, name = line.split()
            got = hashlib.sha256(open(_path(name), "rb").read()).hexdigest()
            if got != want:
                raise SystemExit("data/%s is damaged: its SHA-256 sum differs. Get the file back with git restore." % name)
            n += 1
            if verbose:
                print("  %-28s %8.1f MB  OK" % (name, os.path.getsize(_path(name)) / 1e6))
    return n


def device():
    import torch
    want = os.environ.get("DL_DEVICE", "").strip().lower()
    if want:
        if want.startswith("cuda") and not torch.cuda.is_available():
            raise SystemExit("DL_DEVICE=%s, but PyTorch sees no GPU on this computer" % want)
        return torch.device(want)
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


def show_device(dev=None):
    import torch
    dev = dev or device()
    if dev.type == "cuda":
        return "device: %s (%s), PyTorch %s" % (dev, torch.cuda.get_device_name(dev), torch.__version__.split("+")[0])
    return "device: cpu (%d threads), PyTorch %s" % (torch.get_num_threads(), torch.__version__.split("+")[0])


def seed(n=0):
    import torch
    random.seed(n)
    np.random.seed(n)
    torch.manual_seed(n)


def sync(dev):
    import torch
    if getattr(dev, "type", dev) == "cuda":
        torch.cuda.synchronize()


class Timer:
    def __init__(self, dev=None):
        self.dev = dev
        self.seconds = None

    def __enter__(self):
        sync(self.dev)
        self.t0 = time.perf_counter()
        return self

    def __exit__(self, *exc):
        sync(self.dev)
        self.seconds = time.perf_counter() - self.t0
        return False


def count_params(model, trainable_only=True):
    return sum(p.numel() for p in model.parameters() if p.requires_grad or not trainable_only)
