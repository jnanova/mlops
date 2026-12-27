"""sec.py: what every lab folder of the course shares: seeds, threads, timing, the data and models of the course, the
Fashion-MNIST images, the course's networks, the food data and its grader's features, and small measures.

Seeds and the computer:
    seed(n)                 the same random numbers from Python, NumPy and PyTorch on every run: call it before the
                            first random operation of a program (PyTorch otherwise starts from a random state)
    rng(n)                  a NumPy random Generator seeded with n
    threads(n=None)         sets the threads of PyTorch, and of NumPy and scikit-learn (SEC_THREADS, default 4),
                            and returns the number; a run repeats exactly on the same computer with the same
                            number of threads
    Timer                   with Timer() as t: ...; t.seconds is the time of the block
    show_device()           one line: the device (the CPU), the versions of PyTorch and NumPy, the threads
The course files (data/ and models/; "make data" in l01_target checks every file):
    data_path(name), model_path(name), check_data(), check_models()
Fashion-MNIST:
    fashion(split)          the images (N, 28, 28) as uint8 and their labels (N,): split "train" (60,000) or "test"
                            (10,000); also "A" and "B", the first and the second half of the training images (the
                            owner's data and the attacker's data of the labs)
    to_tensor(x)            uint8 images -> float tensor (N, 1, 28, 28) in [0, 1], the inputs of every network here
    CLASSES                 the ten names of the Fashion-MNIST classes
The course's networks:
    Net(...)                the small convolutional classifier of the course (inputs in [0, 1])
    load_net(name)          a trained network of the course ("fashion_cnn", "fashion_surrogate", "fashion_cnn_at",
                            "fashion_noise025", "fashion_noise050"), in evaluation mode
    predict(model, x)       logits for a tensor of images, in batches, without gradients
    accuracy(model, x, y)   the share of images classified correctly
    train(model, x, y, ...) a plain training loop (Adam, cross-entropy), seeded; returns the losses
The food data:
    food()                  the 6,753 foods as a pandas DataFrame
    grader_data()           (X, y, names, split) for the food grader: the eight nutrients per 100 g of the foods that
                            have all of them and a Nutri-Score grade, y = 1 for grades A and B
    NUTRIENTS               the names of the eight nutrients
Measures:
    wilson(k, n)            the Wilson 95% interval of a proportion k / n
"""
import gzip
import hashlib
import math
import os
import random
import time

import numpy as np

COMMON = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.normpath(os.path.join(COMMON, "..", "data"))
MODELS = os.path.normpath(os.path.join(COMMON, "..", "models"))
CLASSES = ["T-shirt/top", "Trouser", "Pullover", "Dress", "Coat", "Sandal", "Shirt", "Sneaker", "Bag", "Ankle boot"]
NUTRIENTS = ["energy_kcal", "fat", "saturated_fat", "carbohydrates", "sugars", "fibre", "protein", "salt"]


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
    n = n or int(os.environ.get("SEC_THREADS", "4"))
    torch.set_num_threads(n)
    try:                                    # the same limit for the OpenMP and BLAS threads of NumPy and scikit-learn
        from threadpoolctl import threadpool_limits
        threadpool_limits(n)
    except ImportError:
        pass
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
    try:
        import torch
        n = torch.get_num_threads()
        tv = "PyTorch %s (%d thread%s)" % (torch.__version__.split("+")[0], n, "" if n == 1 else "s")
    except ImportError:
        tv = "no PyTorch"
    return "device: cpu; %s, NumPy %s" % (tv, np.__version__)


# ------------------------------------------------------------------ the course files
def data_path(name):
    return os.path.join(DATA, name)


def model_path(name):
    return os.path.join(MODELS, name)


def _check(folder):
    sums = os.path.join(folder, "SHA256SUMS")
    n = 0
    for line in open(sums, encoding="utf-8"):
        if not line.strip():
            continue
        digest, name = line.split(None, 1)
        name = name.strip().lstrip("*")
        h = hashlib.sha256()
        with open(os.path.join(folder, name), "rb") as f:
            for block in iter(lambda: f.read(1 << 20), b""):
                h.update(block)
        if h.hexdigest() != digest:
            raise SystemExit("%s: the file is damaged or was changed (SHA-256 differs); get the file back with git restore"
                             % os.path.join(os.path.basename(folder), name))
        n += 1
    return n


def check_data():
    return _check(DATA)


def check_models():
    return _check(MODELS)


# ------------------------------------------------------------------ Fashion-MNIST
def _idx(path):
    with gzip.open(path, "rb") as f:
        raw = f.read()
    ndim = raw[3]
    dims = [int.from_bytes(raw[4 + 4 * i: 8 + 4 * i], "big") for i in range(ndim)]
    return np.frombuffer(raw, dtype=np.uint8, offset=4 + 4 * ndim).reshape(dims)


def fashion(split="train"):
    pre = "t10k" if split == "test" else "train"
    x = _idx(data_path("%s-images-idx3-ubyte.gz" % pre))
    y = _idx(data_path("%s-labels-idx1-ubyte.gz" % pre)).astype(np.int64)
    if split == "A":
        return x[:30000], y[:30000]
    if split == "B":
        return x[30000:], y[30000:]
    return x, y


def to_tensor(x):
    import torch
    return torch.from_numpy(np.asarray(x, dtype=np.float32) / 255.0).unsqueeze(1)


# ------------------------------------------------------------------ the networks
def _make_net_class():
    from torch import nn

    class Net(nn.Module):
        """The course's classifier of 28 x 28 images in [0, 1]: two convolutional stages (each a convolution, an
        activation and 2 x 2 max pooling), a hidden layer and 10 logits. Net() has about 0.2 million parameters.
        features(x) gives the hidden layer, the network's last representation before the logits."""

        def __init__(self, c1=16, c2=32, hidden=128, kernel=3, act="relu"):
            super().__init__()
            A = {"relu": nn.ReLU, "tanh": nn.Tanh}[act]
            p = kernel // 2
            self.config = dict(c1=c1, c2=c2, hidden=hidden, kernel=kernel, act=act)
            self.body = nn.Sequential(
                nn.Conv2d(1, c1, kernel, padding=p), A(), nn.MaxPool2d(2),
                nn.Conv2d(c1, c2, kernel, padding=p), A(), nn.MaxPool2d(2),
                nn.Flatten(), nn.Linear(c2 * 49, hidden), A())
            self.head = nn.Linear(hidden, 10)

        def features(self, x):
            return self.body(x)

        def forward(self, x):
            return self.head(self.body(x))

    return Net


_NET = None


def Net(**kw):
    global _NET
    if _NET is None:
        _NET = _make_net_class()
    return _NET(**kw)


def load_net(name):
    """A trained network of the course, in evaluation mode. Its shape is read from the file's metadata."""
    import json
    from safetensors import safe_open
    from safetensors.torch import load_file
    path = model_path(name + ".safetensors")
    with safe_open(path, framework="pt") as f:
        config = json.loads(f.metadata()["config"])
    model = Net(**config)
    model.load_state_dict(load_file(path))
    return model.eval()


def save_net(model, path, **meta):
    import json
    from safetensors.torch import save_file
    meta = {k: str(v) for k, v in meta.items()}
    meta["config"] = json.dumps(model.config)
    save_file({k: v.contiguous() for k, v in model.state_dict().items()}, path, metadata=meta)


def predict(model, x, batch=1000):
    import torch
    out = []
    with torch.no_grad():
        for i in range(0, len(x), batch):
            out.append(model(x[i:i + batch]))
    return torch.cat(out)


def accuracy(model, x, y, batch=1000):
    import torch
    y = torch.as_tensor(y)
    return (predict(model, x, batch).argmax(1) == y).float().mean().item()


def train(model, x, y, epochs=1, batch=128, lr=1e-3, seed_=0, augment=None, log_every=0):
    """Adam on the cross-entropy. x: float tensor (N, 1, 28, 28); y: labels. augment(xb, gen) -> xb, if given, is
    applied to every batch (for example adding noise). The order of the batches comes from a generator seeded with
    seed_, so a run repeats. Returns the mean loss of each epoch."""
    import torch
    import torch.nn.functional as F
    y = torch.as_tensor(y)
    g = torch.Generator().manual_seed(seed_)
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    model.train()
    losses = []
    for ep in range(epochs):
        perm = torch.randperm(len(x), generator=g)
        tot, n = 0.0, 0
        for i in range(0, len(x), batch):
            idx = perm[i:i + batch]
            xb, yb = x[idx], y[idx]
            if augment is not None:
                xb = augment(xb, g)
            loss = F.cross_entropy(model(xb), yb)
            opt.zero_grad()
            loss.backward()
            opt.step()
            tot += loss.item() * len(idx)
            n += len(idx)
        losses.append(tot / n)
        if log_every and (ep + 1) % log_every == 0:
            print("  epoch %d: loss %.4f" % (ep + 1, losses[-1]))
    model.eval()
    return losses


# ------------------------------------------------------------------ the food data
def food():
    import pandas as pd
    return pd.read_csv(data_path("food.csv.gz"))


def grader_data():
    """The data of the food grader: the foods with all eight nutrients and a Nutri-Score grade. X: (N, 8) float64
    in grams (energy in kcal) per 100 g; y = 1 for grades A and B, 0 for C, D and E; names; split ("train", "val",
    "test", from a hash of the barcode, as in the course in data wrangling)."""
    d = food()
    d = d.dropna(subset=NUTRIENTS + ["nutriscore_grade"]).reset_index(drop=True)
    X = d[NUTRIENTS].to_numpy(dtype=np.float64)
    y = d["nutriscore_grade"].isin(["A", "B"]).to_numpy().astype(np.int64)
    return X, y, d["product_name"].astype(str).tolist(), d["split"].to_numpy()


# ------------------------------------------------------------------ measures
def wilson(k, n, z=1.96):
    """The Wilson score interval of a proportion: (low, high)."""
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))
