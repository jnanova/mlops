"""minclip.py (Lab 15): contrastive language-image pre-training (CLIP; Radford and others, 2021) in small.

    phrases(looks)                      a breed's description cut into its phrases
    caption(name, looks, rng)           a random caption: some of the phrases, in a random order, the name sometimes
    build_vocab(texts)                  the words of the training captions, with <pad> 0 and <unk> 1
    tokenize(text, vocab, length)       word numbers, cut or padded to `length`
    TextEncoder(vocab_size)             word embeddings + positions -> two transformer layers -> mean -> 128 numbers
    clip_loss(img, txt, scale, same)    the symmetric contrastive loss; images and captions of the same breed count
                                        as matches (same), not as negatives
    class_embeddings(enc, prompts, vocab)   one embedding per class: the mean of its prompts' embeddings (an ensemble)
    zero_shot(img, cls)                 the class whose embedding is closest (cosine) to each image's
"""
import random
import re

import torch
import torch.nn.functional as F
from torch import nn

TEMPLATES = ["a photo of {}", "{}", "a pet: {}", "a picture of {}", "this is {}"]


COLOURS = {"black", "white", "tan", "cream", "brown", "red", "grey", "golden", "blue", "fawn", "brindle", "orange",
           "silver", "bronze", "steel"}


def phrases(looks):
    """'a small dog with a flat face, large eyes and a curled tail' -> ['a small dog', 'a flat face', 'large eyes',
    'a curled tail']: the head phrase, then the parts after "with", split at commas and "and", except inside a list of
    colours ("a black, tan and white coat" stays one phrase) or of single words ("a darker face, ears and tail")."""
    head, _, rest = looks.partition(" with ")
    pieces = [p.strip() for p in re.split(r"(,| and )", rest)]
    parts, cur = [], ""
    for i in range(0, len(pieces), 2):
        frag = pieces[i]
        if not frag:
            continue
        sep = pieces[i - 1] if i else ""
        last = cur.split()[-1].split("-")[-1] if cur else ""
        joins = cur and (len(frag.split()) == 1 or (last in COLOURS or last == "or") and frag.split()[0] in COLOURS)
        if joins:
            cur += (", " if sep == "," else " and ") + frag
        else:
            if cur:
                parts.append(cur)
            cur = frag
    if cur:
        parts.append(cur)
    return [head.strip().rstrip(",")] + parts


def caption(name, looks, rng):
    """The head phrase, then a random non-empty subset of the other phrases in a random order, joined with "with" and
    "and"; with probability 0.5 the breed's name in front ("a Beagle, a small ..."); in a random template."""
    ph = phrases(looks)
    head, rest = ph[0], ph[1:]
    if rest:
        rest = rng.sample(rest, rng.randint(1, len(rest)))
        text = head + " with " + " and ".join(rest)
    else:
        text = head
    if rng.random() < 0.5:
        text = "a %s, %s" % (name, text)
    return rng.choice(TEMPLATES).format(text)


def words(text):
    return re.findall(r"[a-z]+", text.lower())


def build_vocab(texts):
    vocab = {"<pad>": 0, "<unk>": 1}
    for t in texts:
        for w in words(t):
            vocab.setdefault(w, len(vocab))
    return vocab


def tokenize(text, vocab, length=32):
    """The words of text (lower case, letters only: words()), each replaced by its number in vocab or by <unk> (1)
    if it is not there; cut to `length` or padded with <pad> (0). Return a long tensor (length,)."""
    # TODO 15.1: Words to numbers
    raise NotImplementedError("TODO 15.1")


class TextEncoder(nn.Module):
    def __init__(self, vocab_size, dim=128, length=32, layers=2, heads=4, out=128):
        super().__init__()
        self.tok = nn.Embedding(vocab_size, dim, padding_idx=0)
        self.pos = nn.Parameter(torch.randn(1, length, dim) * 0.02)
        layer = nn.TransformerEncoderLayer(dim, heads, 4 * dim, dropout=0.1, batch_first=True, norm_first=True)
        self.enc = nn.TransformerEncoder(layer, layers, enable_nested_tensor=False)
        self.norm = nn.LayerNorm(dim)
        self.proj = nn.Linear(dim, out)

    def forward(self, ids):
        """ids (N, L). Embed the words and add the positions; run self.enc with src_key_padding_mask = (ids == 0) so
        that no word attends to padding; self.norm; average over the positions that are not padding; self.proj.
        Return (N, out)."""
        # TODO 15.2: The text encoder
        raise NotImplementedError("TODO 15.2")


def clip_loss(img, txt, scale, same=None):
    """img, txt (N, D): the embeddings of N images and their N captions; scale: a positive number (the inverse
    temperature). Normalise both; logits = scale img txt^T (N, N). The target of row i is spread evenly over the
    captions j with same[i, j] True (default: the identity: only its own caption). Loss = the mean of the
    cross-entropy of the rows (image to text) and of the columns (text to image) against those targets."""
    # TODO 15.3: The contrastive loss
    raise NotImplementedError("TODO 15.3")


@torch.no_grad()
def class_embeddings(encoder, prompts, vocab, length=32):
    """prompts: a list (one per class) of lists of texts. Encode every text, normalise each embedding, average them
    per class and normalise the average. Return (number of classes, D)."""
    # TODO 15.4: Prompt ensembles
    raise NotImplementedError("TODO 15.4")


def zero_shot(img, cls):
    """img (N, D) image embeddings, cls (K, D) class embeddings. Return the index (N,) of the class of largest cosine
    similarity for each image."""
    # TODO 15.5: Zero-shot classification
    raise NotImplementedError("TODO 15.5")


def seeded(seed):
    return random.Random(seed)
