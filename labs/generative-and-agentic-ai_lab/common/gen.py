"""gen.py: what every lab folder of the generative units shares: seeds, threads, timing, the data and models of the
course, the Fashion-MNIST images, the course's networks, toy distributions in two dimensions, image grids, and the
Frechet distance.

Seeds and the computer:
    seed(n)                 the same random numbers from Python, NumPy and PyTorch on every run: call it before the
                            first random operation of a program (PyTorch otherwise starts from a random state)
    rng(n)                  a NumPy random Generator seeded with n
    threads(n=None)         sets PyTorch's threads (GEN_THREADS, default 4) and returns the number; a run repeats
                            exactly on the same computer with the same number of threads
    Timer                   with Timer() as t: ...; t.seconds is the time of the block
    show_device()           one line: the device (the CPU), the versions of PyTorch, transformers and NumPy, the
                            threads
The course files (data/ and models/; "make data" in l01_vae checks every file):
    data_path(name), model_path(name), check_data(), check_models()
Data:
    fashion(split)          the Fashion-MNIST images (N, 28, 28) as uint8 and their labels (N,): split "train"
                            (60,000) or "test" (10,000)
    to_unit(x)              uint8 images -> float tensor (N, 1, 28, 28) in [-1, 1]
    from_unit(x)            the inverse, clipped: tensor in [-1, 1] -> uint8 array (N, 28, 28)
    CLASSES                 the ten names of the Fashion-MNIST classes
    toy2d(name, n, seed)    n points of a distribution in two dimensions: "moons", "rings", "gauss8", "spiral"
The course's networks (the classes; the weights are in models/):
    UNet(...)               a small U-Net for 28 x 28 images, conditioned on the time t and, optionally, a class
    Classifier()            a small convolutional classifier of Fashion-MNIST; features(x) gives 128 numbers
    AutoEncoder()           28 x 28 images <-> latents of shape (4, 7, 7)
    load_flow(), load_classifier(), load_autoencoder()   the trained networks of the course, ready for use
Measures and pictures:
    frechet(f1, f2)         the Frechet distance between two sets of feature vectors (rows), as in FID
    fd(images, ref_feats, clf)   the Frechet distance of images (uint8) from the reference features, in the
                            feature space of the course classifier ("FD" in the labs)
    grid(images, nrow)      many images (N, 28, 28) as one array, for imshow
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
    n = n or int(os.environ.get("GEN_THREADS", "4"))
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
    try:
        import torch
        n = torch.get_num_threads()
        tv = "PyTorch %s (%d thread%s)" % (torch.__version__.split("+")[0], n, "" if n == 1 else "s")
    except ImportError:
        tv = "no PyTorch"
    try:
        import transformers
        xv = ", transformers %s" % transformers.__version__
    except ImportError:
        xv = ", no transformers"
    return "device: cpu; %s%s, NumPy %s" % (tv, xv, np.__version__)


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


# ------------------------------------------------------------------ data
def _idx(path):
    with gzip.open(path, "rb") as f:
        raw = f.read()
    ndim = raw[3]
    dims = [int.from_bytes(raw[4 + 4 * i: 8 + 4 * i], "big") for i in range(ndim)]
    return np.frombuffer(raw, dtype=np.uint8, offset=4 + 4 * ndim).reshape(dims)


def fashion(split="train"):
    pre = "train" if split == "train" else "t10k"
    x = _idx(data_path("%s-images-idx3-ubyte.gz" % pre))
    y = _idx(data_path("%s-labels-idx1-ubyte.gz" % pre)).astype(np.int64)
    return x, y


def to_unit(x):
    import torch
    return torch.from_numpy(np.asarray(x, dtype=np.float32) / 127.5 - 1.0).unsqueeze(1)


def from_unit(x):
    a = x.detach().cpu().numpy() if hasattr(x, "detach") else np.asarray(x)
    if a.ndim == 4:
        a = a[:, 0]
    return np.clip(np.rint((a + 1.0) * 127.5), 0, 255).astype(np.uint8)


def toy2d(name, n, seed=0):
    g = np.random.default_rng(seed)
    if name == "moons":
        k = g.integers(2, size=n)
        a = g.uniform(0, np.pi, size=n)
        x = np.where(k == 0, np.cos(a), 1 - np.cos(a))
        y = np.where(k == 0, np.sin(a), 0.5 - np.sin(a))
        pts = np.stack([x - 0.5, y - 0.25], 1) * 2.0 + g.normal(0, 0.08, size=(n, 2))
    elif name == "rings":
        r = g.choice([1.0, 2.0], size=n)
        a = g.uniform(0, 2 * np.pi, size=n)
        pts = np.stack([r * np.cos(a), r * np.sin(a)], 1) + g.normal(0, 0.06, size=(n, 2))
    elif name == "gauss8":
        k = g.integers(8, size=n)
        c = np.stack([np.cos(2 * np.pi * k / 8), np.sin(2 * np.pi * k / 8)], 1) * 2.0
        pts = c + g.normal(0, 0.1, size=(n, 2))
    elif name == "spiral":
        t = np.sqrt(g.uniform(0, 1, size=n)) * 3 * np.pi
        pts = np.stack([t * np.cos(t), t * np.sin(t)], 1) / 4.0 + g.normal(0, 0.06, size=(n, 2))
    else:
        raise ValueError("unknown distribution %r" % name)
    return pts.astype(np.float32)


# ------------------------------------------------------------------ the networks
def _torch():
    import torch
    import torch.nn as nn
    import torch.nn.functional as F
    return torch, nn, F


torch_, nn_, F_ = None, None, None


def time_embedding(t, dim):
    """t: (B,) numbers in [0, 1]. The sinusoidal embedding of the transformer's positions, applied to 1000 t."""
    torch, _, _ = _torch()
    half = dim // 2
    freqs = torch.exp(-math.log(10000.0) * torch.arange(half, dtype=torch.float32) / half)
    a = 1000.0 * t.float()[:, None] * freqs[None, :]
    return torch.cat([torch.sin(a), torch.cos(a)], dim=1)


def _make_classes():
    torch, nn, F = _torch()

    class ResBlock(nn.Module):
        def __init__(self, cin, cout, edim):
            super().__init__()
            self.n1 = nn.GroupNorm(8, cin)
            self.c1 = nn.Conv2d(cin, cout, 3, padding=1)
            self.e = nn.Linear(edim, cout)
            self.n2 = nn.GroupNorm(8, cout)
            self.c2 = nn.Conv2d(cout, cout, 3, padding=1)
            self.skip = nn.Conv2d(cin, cout, 1) if cin != cout else nn.Identity()

        def forward(self, x, e):
            h = self.c1(F.silu(self.n1(x)))
            h = h + self.e(e)[:, :, None, None]
            h = self.c2(F.silu(self.n2(h)))
            return h + self.skip(x)

    class UNet(nn.Module):
        """A U-Net for (B, cin, 28, 28) inputs: 28 -> 14 -> 7 and back (a 7 x 7 input stays 7 x 7 with ch of length
        1), nb residual blocks a level on the way down and nb + 1 on the way up, the time t in [0, 1] (and a class
        y, where `classes` means "no class") added to every block. Predicts a tensor shaped like x."""

        def __init__(self, cin=1, ch=(32, 64, 96), classes=10, edim=128, nb=1):
            super().__init__()
            self.edim, self.classes, self.cin = edim, classes, cin
            self.temb = nn.Sequential(nn.Linear(edim, edim), nn.SiLU(), nn.Linear(edim, edim))
            self.cemb = nn.Embedding(classes + 1, edim) if classes else None
            self.inp = nn.Conv2d(cin, ch[0], 3, padding=1)
            self.down = nn.ModuleList()
            self.pool = nn.ModuleList()
            c = ch[0]
            for i, co in enumerate(ch):
                self.down.append(nn.ModuleList([ResBlock(c if j == 0 else co, co, edim) for j in range(nb)]))
                c = co
                if i < len(ch) - 1:
                    self.pool.append(nn.Conv2d(c, c, 3, stride=2, padding=1))
            self.mid = nn.ModuleList([ResBlock(c, c, edim), ResBlock(c, c, edim)])
            self.up = nn.ModuleList()
            self.unpool = nn.ModuleList()
            for i in reversed(range(len(ch))):
                co = ch[i]
                self.up.append(nn.ModuleList([ResBlock(c + co if j == 0 else co, co, edim) for j in range(nb + 1)]))
                c = co
                if i > 0:
                    self.unpool.append(nn.ConvTranspose2d(c, ch[i - 1], 4, stride=2, padding=1))
                    c = ch[i - 1]
            self.out = nn.Sequential(nn.GroupNorm(8, c), nn.SiLU(), nn.Conv2d(c, cin, 3, padding=1))
            nn.init.zeros_(self.out[-1].weight)
            nn.init.zeros_(self.out[-1].bias)

        def forward(self, x, t, y=None):
            e = self.temb(time_embedding(t, self.edim))
            if self.cemb is not None:
                if y is None:
                    y = torch.full((x.shape[0],), self.classes, dtype=torch.long)
                e = e + self.cemb(y)
            h = self.inp(x)
            skips = []
            for i, blocks in enumerate(self.down):
                for b in blocks:
                    h = b(h, e)
                skips.append(h)
                if i < len(self.pool):
                    h = self.pool[i](h)
            for b in self.mid:
                h = b(h, e)
            for i, blocks in enumerate(self.up):
                h = torch.cat([h, skips.pop()], 1)
                for b in blocks:
                    h = b(h, e)
                if i < len(self.unpool):
                    h = self.unpool[i](h)
            return self.out(h)

    class Classifier(nn.Module):
        """Fashion-MNIST classifier: two convolutional stages, then 128 features, then 10 classes. Inputs in
        [-1, 1], shape (B, 1, 28, 28)."""

        def __init__(self):
            super().__init__()
            self.body = nn.Sequential(
                nn.Conv2d(1, 32, 3, padding=1), nn.BatchNorm2d(32), nn.ReLU(),
                nn.Conv2d(32, 32, 3, padding=1), nn.BatchNorm2d(32), nn.ReLU(), nn.MaxPool2d(2),
                nn.Conv2d(32, 64, 3, padding=1), nn.BatchNorm2d(64), nn.ReLU(),
                nn.Conv2d(64, 64, 3, padding=1), nn.BatchNorm2d(64), nn.ReLU(), nn.MaxPool2d(2),
                nn.Flatten(), nn.Linear(64 * 7 * 7, 128), nn.ReLU())
            self.head = nn.Linear(128, 10)

        def features(self, x):
            return self.body(x)

        def forward(self, x):
            return self.head(self.body(x))

    class AutoEncoder(nn.Module):
        """28 x 28 images in [-1, 1] <-> latents (4, 7, 7): 196 numbers for 784 pixels. `scale` makes the latents
        of the training images have standard deviation 1, as latent diffusion models do."""

        def __init__(self, zc=4):
            super().__init__()
            self.enc = nn.Sequential(
                nn.Conv2d(1, 32, 3, padding=1), nn.SiLU(), nn.Conv2d(32, 32, 3, stride=2, padding=1), nn.SiLU(),
                nn.Conv2d(32, 64, 3, padding=1), nn.SiLU(), nn.Conv2d(64, 64, 3, stride=2, padding=1), nn.SiLU(),
                nn.Conv2d(64, zc, 3, padding=1))
            self.dec = nn.Sequential(
                nn.Conv2d(zc, 64, 3, padding=1), nn.SiLU(), nn.ConvTranspose2d(64, 64, 4, stride=2, padding=1),
                nn.SiLU(), nn.Conv2d(64, 32, 3, padding=1), nn.SiLU(),
                nn.ConvTranspose2d(32, 32, 4, stride=2, padding=1), nn.SiLU(), nn.Conv2d(32, 1, 3, padding=1),
                nn.Tanh())
            self.register_buffer("scale", torch.tensor(1.0))

        def encode(self, x):
            return self.enc(x) * self.scale

        def decode(self, z):
            return self.dec(z / self.scale)

        def forward(self, x):
            return self.dec(self.enc(x))

    return UNet, Classifier, AutoEncoder


def __getattr__(name):                           # the classes are made when first used, so that importing gen.py
    if name in ("UNet", "Classifier", "AutoEncoder"):   # does not need PyTorch
        u, c, a = _make_classes()
        globals().update(UNet=u, Classifier=c, AutoEncoder=a)
        return globals()[name]
    raise AttributeError(name)


def _load(cls, name, **kw):
    import torch
    from safetensors.torch import load_file
    net = cls(**kw)
    net.load_state_dict(load_file(model_path(name)))
    net.eval()
    for p in net.parameters():
        p.requires_grad_(False)
    return net


def load_flow():
    """The course's class-conditional flow-matching U-Net of Fashion-MNIST (models/fashion_flow.safetensors)."""
    return _load(__getattr__("UNet"), "fashion_flow.safetensors")


def load_classifier():
    return _load(__getattr__("Classifier"), "fashion_classifier.safetensors")


def load_autoencoder():
    return _load(__getattr__("AutoEncoder"), "fashion_autoencoder.safetensors")


# ------------------------------------------------------------------ measures and pictures
def frechet(f1, f2):
    """The Frechet distance between Gaussians fitted to two sets of feature vectors (rows):
    |m1 - m2|^2 + tr(C1 + C2 - 2 (C1^1/2 C2 C1^1/2)^1/2), computed with symmetric square roots."""
    f1, f2 = np.asarray(f1, dtype=np.float64), np.asarray(f2, dtype=np.float64)
    m1, m2 = f1.mean(0), f2.mean(0)
    c1, c2 = np.cov(f1, rowvar=False), np.cov(f2, rowvar=False)
    w, v = np.linalg.eigh(c1)
    s1 = (v * np.sqrt(np.clip(w, 0, None))) @ v.T
    w2 = np.linalg.eigvalsh(s1 @ c2 @ s1)
    return float(((m1 - m2) ** 2).sum() + np.trace(c1) + np.trace(c2) - 2 * np.sqrt(np.clip(w2, 0, None)).sum())


def features(images, clf, batch=500):
    import torch
    out = []
    with torch.no_grad():
        for i in range(0, len(images), batch):
            out.append(clf.features(to_unit(images[i:i + batch])).numpy())
    return np.concatenate(out)


def fd(images, ref_feats, clf):
    return frechet(features(images, clf), ref_feats)


def grid(images, nrow, pad=1, value=255):
    images = np.asarray(images)
    n, h, w = images.shape
    ncol = int(math.ceil(n / nrow))
    out = np.full((nrow * (h + pad) + pad, ncol * (w + pad) + pad), value, dtype=images.dtype)
    for i in range(n):
        r, c = divmod(i, ncol)
        out[pad + r * (h + pad): pad + r * (h + pad) + h, pad + c * (w + pad): pad + c * (w + pad) + w] = images[i]
    return out
