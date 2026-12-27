"""cv.py: what every lab folder shares: the data and the models of the course, the course network, the device, seeds
and timing.

The data (data/ of the lab files; "make data" in l01_images checks every file):
    pets(split=None)        the Oxford-IIIT Pet data set as a DataFrame, one row per image (name, breed_id, breed,
                            species, split, width, height, head box, heads, pet box, pet_parts, orig_width,
                            orig_height, note); split "train", "val" or "test" (the locked test set) keeps those rows
    breeds()                the 37 breeds as a DataFrame (breed_id, breed, species, images, looks)
    image_path(name)        the path of the JPEG file of an image, such as "Abyssinian_1"
    read_rgb(name)          the image as a NumPy array of shape (H, W, 3), dtype uint8 (decoded by Pillow)
    read_image(name)        the image as a PyTorch tensor of shape (3, H, W), dtype uint8 (decoded by Pillow)
    jpeg(x, quality)        an image (3, H, W) of uint8 after a round trip through a JPEG file of that quality,
                            written and read back in memory by Pillow: the artefacts of compression
    read_trimap(name)       the published trimap as a NumPy array (H, W) of 1 (pet), 2 (background), 3 (border)
    read_mask(name)         the trimap as class numbers for segmentation, a tensor (H, W) of int64: 0 background,
                            1 pet, IGNORE (255) for the border, which no loss and no measure counts
    CLASSES, SPECIES        the 37 breed names in the order of breed_id; "cat" or "dog" for each
    MEAN, STD               the per-channel mean and standard deviation of the course network's training images
                            (those of ImageNet), for normalising its inputs
    normalise(x)            a float image (or batch) with values in [0, 1] normalised by MEAN and STD
    UNSEEN_BREEDS           the ten breed numbers that Labs 14 and 15 keep out of training
The course network (models/ of the course; see models/README.md):
    ResNetS(num_classes)    the course's residual network: a stem and four stages of two basic blocks,
                            widths 32, 64, 128 and 256, 2.8 million numbers (ResNet-18's design at half
                            its widths); features(x) gives the four stages
    load_model(name)        a network of models/ with its trained weights, in evaluation mode, on the CPU:
                            "resnet_s_nette20" (pretrained on 20 classes of ImageNet), "resnet_s_pets37" (fine-tuned
                            on the 37 breeds)
    model_path(name)        the path of a model file, such as model_path("centernet_mosaics"), the course's detector
The computer:
    device()                torch.device("cuda") when a GPU is there, else "cpu"; CV_DEVICE (cpu or cuda) chooses
    seed(n)                 the same random numbers from Python, NumPy and PyTorch on every run
    Timer                   with Timer() as t: ...; t.seconds is the time of the block
    count_params(model)     the number of numbers the model learns (trainable_only=False: all of them)
    show_device()           one line: the device, the versions of PyTorch and torchvision, and the threads
"""
import hashlib
import os
import random
import time

import numpy as np

COMMON = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.normpath(os.path.join(COMMON, "..", "data"))
MODELS = os.path.normpath(os.path.join(COMMON, "..", "models"))
IGNORE = 255
MEAN = (0.485, 0.456, 0.406)
STD = (0.229, 0.224, 0.225)
_cache = {}


def _path(name, root=DATA):
    p = os.path.join(root, name)
    if not os.path.exists(p):
        raise SystemExit("cv.py: %s is missing from %s. Get the file back with git restore, or ask your teacher for the "
                         "folder %s/." % (name, root, os.path.basename(root)))
    return p


def data_path(name):
    """The path of a file of data/, such as "pets/pets.csv"."""
    return _path(name)


def pets(split=None):
    import pandas as pd
    if "pets" not in _cache:
        _cache["pets"] = pd.read_csv(_path("pets/pets.csv"), keep_default_na=False,
                                     na_values={c: [""] for c in ("head_x0", "head_y0", "head_x1", "head_y1",
                                                                  "pet_x0", "pet_y0", "pet_x1", "pet_y1", "heads")})
    df = _cache["pets"]
    if split is None:
        return df.copy()
    if split not in ("train", "val", "test"):
        raise ValueError("split is train, val or test, not %r" % (split,))
    return df[df["split"] == split].reset_index(drop=True)


def breeds():
    import pandas as pd
    if "breeds" not in _cache:
        _cache["breeds"] = pd.read_csv(_path("pets/breeds.csv"))
    return _cache["breeds"].copy()


def _names():
    if "classes" not in _cache:
        b = breeds()
        _cache["classes"] = (list(b["breed"]), list(b["species"]))
    return _cache["classes"]


class _Lazy(list):
    """A list filled from breeds.csv when it is first used (so that importing cv.py reads no file)."""

    def __init__(self, k):
        super().__init__()
        self.k = k

    def _fill(self):
        if not super().__len__():
            self.extend(_names()[self.k])

    def __getitem__(self, i):
        self._fill()
        return super().__getitem__(i)

    def __len__(self):
        self._fill()
        return super().__len__()

    def __iter__(self):
        self._fill()
        return super().__iter__()

    def index(self, *a):
        self._fill()
        return super().index(*a)


CLASSES = _Lazy(0)
SPECIES = _Lazy(1)


def image_path(name):
    return _path(os.path.join("pets", "images", name + ".jpg"))


def read_rgb(name):
    from PIL import Image
    with Image.open(image_path(name)) as im:
        return np.array(im.convert("RGB"))


def read_image(name):
    # Pillow, not torchvision.io: torchvision's image decoders are deprecated since torchvision 0.29 (in favour of
    # TorchCodec). Both give the same pixels for every photograph of the course.
    import torch
    return torch.from_numpy(read_rgb(name)).permute(2, 0, 1).contiguous()


def jpeg(x, quality):
    """x: an image (3, H, W) of uint8. Return it as uint8 (3, H, W) after it is saved as a JPEG file of the given
    quality (1 to 95; Pillow's default chroma subsampling, 4:2:0) in memory and read back."""
    import io

    import torch
    from PIL import Image
    buf = io.BytesIO()
    Image.fromarray(x.permute(1, 2, 0).contiguous().numpy()).save(buf, "JPEG", quality=int(quality))
    buf.seek(0)
    with Image.open(buf) as im:
        return torch.from_numpy(np.array(im.convert("RGB"))).permute(2, 0, 1).contiguous()


def read_trimap(name):
    from PIL import Image
    with Image.open(_path(os.path.join("pets", "trimaps", name + ".png"))) as im:
        return np.array(im)


def read_mask(name):
    import torch
    t = read_trimap(name)
    m = np.full(t.shape, IGNORE, dtype=np.int64)
    m[t == 1] = 1
    m[t == 2] = 0
    return torch.from_numpy(m)


def normalise(x):
    import torch
    mean = torch.tensor(MEAN, dtype=x.dtype, device=x.device).view(3, 1, 1)
    std = torch.tensor(STD, dtype=x.dtype, device=x.device).view(3, 1, 1)
    return (x - mean) / std


# ------------------------------------------------------------------ the course network
def _build_resnet_s():
    from torch import nn
    import torch.nn.functional as F

    class BasicBlock(nn.Module):
        """Two 3 x 3 convolutions with batch norm, and a shortcut (a 1 x 1 convolution when the shape changes)."""

        def __init__(self, cin, cout, stride=1):
            super().__init__()
            self.conv1 = nn.Conv2d(cin, cout, 3, stride, 1, bias=False)
            self.bn1 = nn.BatchNorm2d(cout)
            self.conv2 = nn.Conv2d(cout, cout, 3, 1, 1, bias=False)
            self.bn2 = nn.BatchNorm2d(cout)
            self.shortcut = None
            if stride != 1 or cin != cout:
                self.shortcut = nn.Sequential(nn.Conv2d(cin, cout, 1, stride, bias=False), nn.BatchNorm2d(cout))

        def forward(self, x):
            y = F.relu(self.bn1(self.conv1(x)))
            y = self.bn2(self.conv2(y))
            return F.relu(y + (x if self.shortcut is None else self.shortcut(x)))

    class ResNetS(nn.Module):
        """The course network. stem: 3 x 3 convolution of stride 2 (32 channels), then a 3 x 3 convolution; four
        stages of two basic blocks, of widths 32, 64, 128 and 256, the first block of stages 2 to 4 of stride 2;
        then global average pooling and a linear classifier. The stages work at 1/2, 1/4, 1/8 and 1/16 of the
        input's size: a 112 x 112 image gives maps of 56, 28, 14 and 7 pixels."""

        WIDTHS = (32, 64, 128, 256)

        def __init__(self, num_classes=20):
            super().__init__()
            w = self.WIDTHS
            self.stem = nn.Sequential(nn.Conv2d(3, w[0], 3, 2, 1, bias=False), nn.BatchNorm2d(w[0]),
                                      nn.ReLU(inplace=True), nn.Conv2d(w[0], w[0], 3, 1, 1, bias=False),
                                      nn.BatchNorm2d(w[0]), nn.ReLU(inplace=True))
            stages, cin = [], w[0]
            for i, c in enumerate(w):
                stages.append(nn.Sequential(BasicBlock(cin, c, 1 if i == 0 else 2), BasicBlock(c, c)))
                cin = c
            self.stage1, self.stage2, self.stage3, self.stage4 = stages
            self.head = nn.Linear(w[-1], num_classes)
            for m in self.modules():
                if isinstance(m, nn.Conv2d):
                    nn.init.kaiming_normal_(m.weight, mode="fan_out", nonlinearity="relu")
            for m in self.modules():                 # each block starts as the identity (its last BN scale 0)
                if isinstance(m, BasicBlock):
                    nn.init.zeros_(m.bn2.weight)

        def features(self, x):
            """The outputs of the four stages, as a list: strides 2, 4, 8 and 16."""
            x = self.stem(x)
            out = []
            for s in (self.stage1, self.stage2, self.stage3, self.stage4):
                x = s(x)
                out.append(x)
            return out

        def embed(self, x):
            """The 256 numbers the classifier sees: the last stage, averaged over the positions."""
            return self.features(x)[-1].mean(dim=(2, 3))

        def forward(self, x):
            return self.head(self.embed(x))

    return BasicBlock, ResNetS


def ResNetS(num_classes=20):
    if "resnet" not in _cache:
        _cache["resnet"] = _build_resnet_s()
    return _cache["resnet"][1](num_classes)


MODEL_CLASSES = {"resnet_s_nette20": 20, "resnet_s_pets37": 37}

# The ten breeds kept out of training in Labs 14 and 15 (retrieval and zero-shot recognition of breeds never seen):
# three cats and seven dogs whose descriptions share words with seen breeds (spotted, colour-point, black, fluffy, ...)
UNSEEN_BREEDS = (3, 7, 8, 11, 18, 19, 21, 22, 26, 35)


def model_path(name):
    return _path(name + ".pt", MODELS)


def load_model(name="resnet_s_nette20"):
    import torch
    if name not in MODEL_CLASSES:
        raise ValueError("no model %r in models/: %s" % (name, ", ".join(MODEL_CLASSES)))
    m = ResNetS(MODEL_CLASSES[name])
    m.load_state_dict(torch.load(model_path(name), map_location="cpu", weights_only=True))
    return m.eval()


# ------------------------------------------------------------------ checks of the course
def _check(root, label, verbose):
    n = 0
    with open(_path("SHA256SUMS", root)) as f:
        for line in f:
            want, name = line.split(None, 1)
            name = name.strip()
            with open(_path(name, root), "rb") as f:
                got = hashlib.sha256(f.read()).hexdigest()
            if got != want:
                raise SystemExit("%s/%s is damaged: its SHA-256 sum differs. Get the file back with git restore."
                                 % (label, name))
            n += 1
    if verbose:
        print("  %-8s %5d files OK" % (label + "/", n))
    return n


def check_data(verbose=True):
    """Checks every file of data/ against SHA256SUMS; returns the number of files checked."""
    return _check(DATA, "data", verbose)


def check_models(verbose=True):
    """Checks every file of models/ against models/SHA256SUMS; returns the number of files checked."""
    return _check(MODELS, "models", verbose)


# ------------------------------------------------------------------ the computer
def device():
    import torch
    want = os.environ.get("CV_DEVICE", "").strip().lower()
    if want:
        if want.startswith("cuda") and not torch.cuda.is_available():
            raise SystemExit("CV_DEVICE=%s, but PyTorch sees no GPU on this computer" % want)
        return torch.device(want)
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


def show_device(dev=None):
    import torch
    import torchvision
    dev = dev or device()
    v = "PyTorch %s, torchvision %s" % (torch.__version__.split("+")[0], torchvision.__version__.split("+")[0])
    if dev.type == "cuda":
        return "device: %s (%s), %s" % (dev, torch.cuda.get_device_name(dev), v)
    return "device: cpu (%d threads), %s" % (torch.get_num_threads(), v)


def seed(n=0):
    random.seed(n)
    np.random.seed(n)
    try:
        import torch
        torch.manual_seed(n)
    except ImportError:
        pass


class Timer:
    def __init__(self):
        self.seconds = None

    def __enter__(self):
        self.t0 = time.perf_counter()
        return self

    def __exit__(self, *exc):
        self.seconds = time.perf_counter() - self.t0
        return False


def count_params(model, trainable_only=True):
    return sum(p.numel() for p in model.parameters() if p.requires_grad or not trainable_only)
