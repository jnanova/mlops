"""nlp.py: what every lab folder shares: the data and the models of the course, the device, seeds and timing.

The data (data/ of the lab files; "make data" in l01_text checks every file):
    food()                  the food data set: packaged foods sold in India (Open Food Facts), one row per product,
                            as a DataFrame (code, product_name, brand, quantity, food_group, food_subgroup,
                            nova_group, nutriscore_grade, energy_kcal and the NUTRIENTS, additives, labels,
                            ingredients, ingredients_raw, split)
    food_split(df, split)   the rows of df in "train", "val", "val_a", "val_b" or "test" (test: the locked test set of
                            the earlier courses, CRC-32 of the barcode, remainder 0 on 5; val: remainder 1, cut in two
                            halves val_a and val_b by another CRC-32)
    books()                 the 18 books of the course as {file name: text}
    book_words(names=None)  the words of the books (or of the named ones), lower case, in order
    udhr()                  the Universal Declaration of Human Rights as {language code: text}; LANGUAGES names them
    conllu_path(name)       the path of a treebank file of data/ud, such as "en_ewt-ud-train.conllu.gz"
    data_path(name)         the path of any file of data/, such as "cmudict.txt.gz"
    uner_path(name)         the path of a named-entity file of data/uner, such as "en_ewt-ud-train.iob2.gz"
    course(name)            a file of data/course (made from the food data) as a list of dicts, one per line
    GROUPS                  the nine food groups of the classification labs
The course models (models/ of the course; see models/README.md):
    model_path(name)        the folder of "foodgpt-base", "foodgpt-chat", "foodbert" or "foodbert-sim"
    tokenizer(name)         a tokenizers.Tokenizer: "gpt2", "smollm2", "qwen3" (byte-level BPE), "mbert", "muril"
                            (WordPiece), or the course's own "foodgpt" and "foodbert"
    load_gpt(name)          (model, tokeniser) of a foodgpt model, in evaluation mode, on the CPU in float32
    load_bert(name, kind)   (model, tokeniser) of a foodbert model: kind "base" (the encoder), "mlm" (with its head
                            for masked tokens)
The computer:
    device()                torch.device("cuda") when a GPU is there, else "cpu"; NLP_DEVICE (cpu or cuda) chooses
    seed(n)                 the same random numbers from Python, NumPy and PyTorch on every run
    Timer                   with Timer() as t: ...; t.seconds is the time of the block
    count_params(model)     the number of numbers the model learns (trainable_only=False: all of them)
    show_device()           one line: the device, the versions of PyTorch and transformers, and the threads
"""
import gzip
import hashlib
import json
import os
import random
import re
import time
import zlib

import numpy as np

COMMON = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.normpath(os.path.join(COMMON, "..", "data"))
MODELS = os.path.normpath(os.path.join(COMMON, "..", "models"))
NUTRIENTS = ["fat", "saturated_fat", "carbohydrates", "sugars", "added_sugars", "fibre", "protein", "salt"]
GROUPS = ["Beverages", "Cereals and potatoes", "Composite foods", "Fats and sauces", "Fish, Meat, Eggs",
          "Fruits and vegetables", "Milk and dairy products", "Salty snacks", "Sugary snacks"]
LANGUAGES = {"eng": "English", "hin": "Hindi", "ben": "Bengali", "mar": "Marathi", "guj": "Gujarati",
             "pan": "Punjabi", "urd": "Urdu", "tam": "Tamil", "kan": "Kannada", "mal": "Malayalam",
             "san": "Sanskrit"}
_cache = {}


def _path(name, root=DATA):
    p = os.path.join(root, name)
    if not os.path.exists(p):
        raise SystemExit("nlp.py: %s is missing from %s. Get the file back with git restore, or ask your teacher for the "
                         "folder %s/." % (name, root, os.path.basename(root)))
    return p


def food():
    import pandas as pd
    if "food" not in _cache:
        _cache["food"] = pd.read_csv(_path("food.csv.gz"), dtype={"code": str, "nova_group": "Int8"})
    return _cache["food"].copy()


def val_half(code):
    return "val_a" if zlib.crc32(("half" + str(code)).encode()) % 2 == 0 else "val_b"


def food_split(df, split):
    if split in ("train", "val", "test"):
        return df[df["split"] == split].reset_index(drop=True)
    if split in ("val_a", "val_b"):
        v = df[df["split"] == "val"]
        return v[v["code"].map(val_half) == split].reset_index(drop=True)
    raise ValueError("split is train, val, val_a, val_b or test, not %r" % (split,))


def books():
    d = _path("gutenberg")
    return {f: open(os.path.join(d, f), encoding="latin-1").read() for f in sorted(os.listdir(d))
            if f.endswith(".txt")}


def book_words(names=None):
    out = []
    for f, text in books().items():
        if names is None or f in names:
            out += re.findall(r"[a-z]+(?:'[a-z]+)?", text.lower())
    return out


def udhr():
    d = _path("udhr")
    return {c: open(os.path.join(d, c + ".txt"), encoding="utf-8").read() for c in LANGUAGES}


def conllu_path(name):
    return _path(os.path.join("ud", name))


def data_path(name):
    """The path of a file of data/, such as "cmudict.txt.gz"."""
    return _path(name)


def uner_path(name):
    return _path(os.path.join("uner", name))


def course(name):
    with open(_path(os.path.join("course", name)), encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def open_text(path):
    """A text file of the course, gzipped or not, as one string."""
    if path.endswith(".gz"):
        with gzip.open(path, "rt", encoding="utf-8") as f:
            return f.read()
    return open(path, encoding="utf-8").read()


def check_data(verbose=True):
    """Checks every file of data/ against SHA256SUMS; returns the number of files checked."""
    n = 0
    with open(_path("SHA256SUMS")) as f:
        for line in f:
            want, name = line.split(None, 1)
            name = name.strip()
            got = hashlib.sha256(open(_path(name), "rb").read()).hexdigest()
            if got != want:
                raise SystemExit("data/%s is damaged: its SHA-256 sum differs. Get the file back with git restore." % name)
            n += 1
            if verbose:
                print("  %-42s %8.2f MB  OK" % (name, os.path.getsize(_path(name)) / 1e6))
    return n


def check_models(verbose=True):
    """Checks every file of models/ against models/SHA256SUMS; returns the number of files checked."""
    n = 0
    with open(_path("SHA256SUMS", MODELS)) as f:
        for line in f:
            want, name = line.split(None, 1)
            name = name.strip()
            got = hashlib.sha256(open(_path(name, MODELS), "rb").read()).hexdigest()
            if got != want:
                raise SystemExit("models/%s is damaged: its SHA-256 sum differs. Get the file back with git restore." % name)
            n += 1
            if verbose and name.endswith(".safetensors"):
                print("  %-42s %8.2f MB  OK" % (name, os.path.getsize(_path(name, MODELS)) / 1e6))
    return n


def model_path(name):
    return _path(name, MODELS)


QWEN_SPLIT = (r"(?i:'s|'t|'re|'ve|'m|'ll|'d)|[^\r\n\p{L}\p{N}]?\p{L}+|\p{N}| ?[^\s\p{L}\p{N}]+[\r\n]*|\s*[\r\n]+"
              r"|\s+(?!\S)|\s+")


def tokenizer(name):
    """The tokeniser name as a tokenizers.Tokenizer. Qwen3 is put together from its vocab.json and merges.txt with
    the pre-tokeniser of its tokenizer.json (NFC, then the split above, then bytes); MuRIL from its vocab.txt with
    BERT's cased normaliser and pre-tokeniser."""
    from tokenizers import Regex, Tokenizer, decoders, models, normalizers, pre_tokenizers
    if name in ("foodgpt", "foodbert"):
        return Tokenizer.from_file(os.path.join(model_path(name + "-tok"), "tokenizer.json"))
    d = _path(os.path.join("tokenizers", name))
    if name == "qwen3":
        t = Tokenizer(models.BPE.from_file(os.path.join(d, "vocab.json"), os.path.join(d, "merges.txt")))
        t.normalizer = normalizers.NFC()
        t.pre_tokenizer = pre_tokenizers.Sequence([
            pre_tokenizers.Split(Regex(QWEN_SPLIT), behavior="isolated"),
            pre_tokenizers.ByteLevel(add_prefix_space=False, use_regex=False)])
        t.decoder = decoders.ByteLevel()
        return t
    if name == "muril":
        t = Tokenizer(models.WordPiece.from_file(os.path.join(d, "vocab.txt"), unk_token="[UNK]"))
        t.normalizer = normalizers.BertNormalizer(lowercase=False, strip_accents=False)
        t.pre_tokenizer = pre_tokenizers.BertPreTokenizer()
        t.decoder = decoders.WordPiece()
        return t
    return Tokenizer.from_file(os.path.join(d, "tokenizer.json"))


def _quiet():
    """Keep the outputs of the labs readable: no progress bars or load reports from transformers (a base encoder
    loaded from a checkpoint of masked language modelling would otherwise list the unused prediction head)."""
    import transformers
    transformers.logging.set_verbosity_error()
    transformers.logging.disable_progress_bar()


def load_gpt(name="foodgpt-chat"):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    _quiet()
    tok = AutoTokenizer.from_pretrained(model_path(name))
    model = AutoModelForCausalLM.from_pretrained(model_path(name), dtype=torch.float32)
    return model.eval(), tok


def load_bert(name="foodbert", kind="base"):
    import torch
    from transformers import AutoModel, AutoModelForMaskedLM, AutoTokenizer
    _quiet()
    tok = AutoTokenizer.from_pretrained(model_path(name))
    if kind == "mlm":
        model = AutoModelForMaskedLM.from_pretrained(model_path(name), dtype=torch.float32)
    else:
        model = AutoModel.from_pretrained(model_path(name), dtype=torch.float32, add_pooling_layer=False)
    return model.eval(), tok


def device():
    import torch
    want = os.environ.get("NLP_DEVICE", "").strip().lower()
    if want:
        if want.startswith("cuda") and not torch.cuda.is_available():
            raise SystemExit("NLP_DEVICE=%s, but PyTorch sees no GPU on this computer" % want)
        return torch.device(want)
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


def show_device(dev=None):
    import torch
    import transformers
    dev = dev or device()
    v = "PyTorch %s, transformers %s" % (torch.__version__.split("+")[0], transformers.__version__)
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
