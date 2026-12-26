"""regularise.py (Lab 5): a network that can memorise 2,000 images, and four ways to make it learn instead:
weight decay, dropout, data augmentation and early stopping.

    Dropout(p)                          inverted dropout written out: zero each unit with probability p in
                                        training and scale the rest by 1 / (1 - p); nothing in evaluation
    shift_flip(x, max_shift, gen)       each image moved by up to max_shift pixels in each direction, and turned
                                        left to right with probability 1/2
    AugmentedLoader(loader, gen)        the batches of loader, each augmented with shift_flip on the way out
    decay_groups(model, wd)             two parameter groups: weights with weight decay wd, biases and
                                        normalisation parameters without
    EarlyStopping(patience)             stops when the validation loss has not improved for patience epochs,
                                        and keeps the best weights
    run(config, epochs, seed)           trains the network of the lab with a configuration; its history and best
                                        validation accuracy (given)
"""
import copy
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
from torch import nn  # noqa: E402

import images  # noqa: E402
import train as T  # noqa: E402

N_TRAIN = 2000


class Dropout(nn.Module):
    """In training mode: a mask of 0s and 1s, each 1 with probability 1 - p (torch.rand_like(x) >= p, or
    torch.bernoulli), and x * mask / (1 - p). In evaluation mode (self.training is False), or with p = 0, x as it
    is. The division keeps the expected value of each unit the same in both modes."""
    # TODO 5.1: Inverted dropout
    def __init__(self, p=0.5):
        super().__init__()
        raise NotImplementedError("TODO 5.1")


def shift_flip(x, max_shift=2, gen=None):
    """x is N x 1 x 28 x 28 (normalised: the background is the smallest value, x.min()). Pad every side with
    max_shift pixels of the background value (nn.functional.pad with mode="constant", value=x.min()); for each
    image draw dx and dy in [0, 2 max_shift] (torch.randint with generator=gen) and cut the 28 x 28 window at
    (dy, dx); then turn left to right (flip of the last axis) the images for which torch.rand(..., generator=gen)
    < 0.5. Return a new tensor of the same shape."""
    # TODO 5.2: Augmentation: small shifts and mirror images
    raise NotImplementedError("TODO 5.2")


class AugmentedLoader:
    """Wraps a DataLoader: iterating over it gives the batches (x, y) of the loader with x replaced by
    shift_flip(x, 2, self.gen). len() is the loader's length. The validation loader is never augmented."""
    # TODO 5.3: A loader that augments each batch as it goes
    def __init__(self, loader, gen):
        raise NotImplementedError("TODO 5.3")


def decay_groups(model, wd):
    """Weight decay belongs on the weights of Linear and convolutional layers, not on biases or the gamma and beta of
    a normalisation layer: their size carries no risk of overfitting. Split model.named_parameters() by
    p.dim() >= 2 (a matrix or a kernel) and return [{"params": [those], "weight_decay": wd}, {"params": [the rest],
    "weight_decay": 0.0}]."""
    # TODO 5.4: Weight decay on the weights only
    raise NotImplementedError("TODO 5.4")


class EarlyStopping:
    """step(val_loss, model) returns True when training should stop. Keep self.best (the lowest val_loss so far,
    start at infinity), self.best_state (a deep copy of model.state_dict() at that point) and a count of the epochs
    since the last improvement; stop when the count reaches patience. restore(model) loads best_state."""
    # TODO 5.5: Early stopping that keeps the best weights
    def __init__(self, patience=5):
        raise NotImplementedError("TODO 5.5")


def net(p_drop=0.0):
    """Given: the network of the lab, large enough to memorise 2,000 images: 784 -> 512 -> 512 -> 10, ReLU, with
    your Dropout after each hidden layer when p_drop > 0."""
    layers = [nn.Flatten(), nn.Linear(784, 512), nn.ReLU()]
    if p_drop:
        layers.append(Dropout(p_drop))
    layers += [nn.Linear(512, 512), nn.ReLU()]
    if p_drop:
        layers.append(Dropout(p_drop))
    layers.append(nn.Linear(512, 10))
    return nn.Sequential(*layers)


def run(config, epochs=60, seed=0, dev="cpu", patience=None):
    """Given: config is a dict with any of wd (weight decay), p_drop, augment (True or False). AdamW, lr 1e-3,
    batches of 100, on the 2,000 training images; validation on the 10,000 validation images. With patience,
    early stopping; the model ends with its best weights. Returns (model, history, stopped_at)."""
    torch.manual_seed(seed)
    tr, va = images.loaders(batch=100, n_train=N_TRAIN, seed=seed)
    if config.get("augment"):
        tr = AugmentedLoader(tr, torch.Generator().manual_seed(seed + 1))
    model = net(config.get("p_drop", 0.0)).to(dev)
    opt = torch.optim.AdamW(decay_groups(model, config.get("wd", 0.0)), lr=1e-3)
    lossf = nn.CrossEntropyLoss()
    stop = EarlyStopping(patience) if patience else None
    hist = []
    for e in range(1, epochs + 1):
        tl = T.train_epoch(model, tr, opt, lossf, dev)
        vl, va_acc = T.evaluate(model, va, lossf, dev)
        trl, tr_acc = T.evaluate(model, tr if not config.get("augment") else tr.loader, lossf, dev)
        hist.append(dict(epoch=e, train_loss=trl, train_acc=tr_acc, val_loss=vl, val_acc=va_acc, step_loss=tl))
        if stop and stop.step(vl, model):
            stop.restore(model)
            return model, hist, e
    if stop:
        stop.restore(model)
    return model, hist, None
