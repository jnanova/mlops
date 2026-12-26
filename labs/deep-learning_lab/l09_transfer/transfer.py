"""transfer.py (Lab 9): transfer learning inside Fashion-MNIST. A small ResNet learns the five SOURCE classes
(T-shirt/top, Trouser, Pullover, Dress, Coat) from about 25,000 images. Its body is then moved to the five TARGET classes
(Sandal, Shirt, Sneaker, Bag, Ankle boot), for which only a few labelled images are given, and four strategies are
compared: training from scratch, a linear probe on frozen features, fine-tuning everything, and fine-tuning with a
smaller learning rate for the body.

    SOURCE, TARGET              the labels of the two halves
    source_network(dev)         the pretrained network (given): trained once and kept in out/source_resnet.pt
    few_shot(per_class, seed)   (x, y): per_class labelled training images of each target class, normalised,
                                labels renumbered 0 to 4
    new_head(model, n)          the same network with a fresh last layer of n outputs
    freeze_body(model)          only the head learns; returns the number of parameters that still learn
    set_bn_eval(model)          every batch-norm layer to evaluation mode (frozen running statistics)
    two_rates(model, body_lr, head_lr)   parameter groups with one learning rate for the body, one for the head
    train_steps(model, x, y, opt, steps, batch, seed, frozen)   training on a small set by random batches
    run(strategy, per_class, dev, seed)  one strategy on one size; the accuracy on the target validation images
"""
import copy
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
from torch import nn  # noqa: E402

import dl  # noqa: E402
import images  # noqa: E402
import train as T  # noqa: E402

SOURCE, TARGET = [0, 1, 2, 3, 4], [5, 6, 7, 8, 9]
HERE = os.path.dirname(os.path.abspath(__file__))
CKPT = os.path.join(HERE, "out", "source_resnet.pt")


def resnet(n_classes=5):
    """Given: the small ResNet of Lab 8 (widths 16, 32, 64), from common/nets.py."""
    import nets
    return nets.SmallResNet((16, 32, 64), n_classes)


def source_network(dev, verbose=False):
    """Given: the network trained on the five source classes (4 epochs, AdamW, warm-up and cosine), loaded from
    out/source_resnet.pt, or trained and saved there the first time."""
    import optimsched
    dl.seed(0)                  # before the network is made, so that its first weights are the same on every run
    m = resnet(5)
    if os.path.exists(CKPT):
        m.load_state_dict(torch.load(CKPT, weights_only=True))
        return m.to(dev)
    m = m.to(dev)
    tr, va = images.loaders(batch=128, seed=0, classes=SOURCE)
    opt = torch.optim.AdamW(m.parameters(), lr=2e-3, weight_decay=0.05)
    sch = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: optimsched.warmup_cosine(s, len(tr) // 2, 4 * len(tr)))
    T.fit(m, tr, va, opt, nn.CrossEntropyLoss(), dev, epochs=4, sched=sch, keep_best=False,
          log=print if verbose else None)
    os.makedirs(os.path.dirname(CKPT), exist_ok=True)
    torch.save(m.state_dict(), CKPT)
    return m


def few_shot(per_class, seed=0):
    """From the training images of the TARGET classes, per_class of each (images.balanced, with seed), normalised
    (images.normalise); the labels renumbered 0 to 4 in the order of TARGET. Return (x, y)."""
    # TODO 9.1: A few labelled images of each target class
    raise NotImplementedError("TODO 9.1")


def new_head(model, n):
    """A deep copy of model whose last layer (model.head[-1], an nn.Linear) is replaced by a new nn.Linear with the
    same number of inputs and n outputs. The body keeps its trained weights."""
    # TODO 9.2: A new head on a trained body
    raise NotImplementedError("TODO 9.2")


def freeze_body(model):
    """requires_grad False for every parameter outside model.head, True inside it. Return the number of numbers
    that still learn."""
    # TODO 9.3: Freeze the body
    raise NotImplementedError("TODO 9.3")


def set_bn_eval(model):
    """model.train() still changes the running mean and variance of every batch-norm layer, even when its gamma and
    beta are frozen: on 50 images they would drift away from the statistics the body was trained with. Put every
    nn.BatchNorm2d (and nn.BatchNorm1d) of the model in evaluation mode; return how many there are."""
    # TODO 9.4: Frozen means frozen: batch norm in evaluation mode
    raise NotImplementedError("TODO 9.4")


def two_rates(model, body_lr, head_lr):
    """Two parameter groups for an optimiser: the parameters outside model.head with lr body_lr, those inside it
    with lr head_lr."""
    # TODO 9.5: Two learning rates: a gentle one for the body
    raise NotImplementedError("TODO 9.5")


def train_steps(model, x, y, opt, steps=150, batch=32, seed=0, frozen=False):
    """steps updates, each on batch images drawn at random (with replacement) from (x, y) with a generator seeded
    by seed: torch.randint(len(x), (batch,), generator=g). model.train() before each step and, if frozen,
    set_bn_eval(model) after it. The data are already on the model's device. Return the list of losses."""
    # TODO 9.6: Training on a small set, by random batches
    raise NotImplementedError("TODO 9.6")


_VAL = {}


def target_val(dev):
    """Given: the validation images of the target classes, normalised, labels 0 to 4 (cached)."""
    if dev not in _VAL:
        _, va = images.loaders(batch=1000, classes=TARGET)
        _VAL[dev] = va
    return _VAL[dev]


def run(strategy, per_class, dev, seed=0, steps=150, source=None):
    """Given: one experiment. strategy is "scratch" (a new ResNet, AdamW lr 2e-3), "probe" (the source network with
    a new head, body frozen, AdamW lr 1e-2 on the head), "finetune" (new head, everything learns at lr 2e-3) or
    "finetune, body lr / 10" (body 2e-4, head 2e-3). Returns the accuracy on the target validation images."""
    x, y = few_shot(per_class, seed)
    x, y = x.to(dev), y.to(dev)
    torch.manual_seed(seed)
    source = source if source is not None else source_network(dev)
    frozen = False
    if strategy == "scratch":
        m = resnet(5).to(dev)
        opt = torch.optim.AdamW(m.parameters(), lr=2e-3)
    elif strategy == "probe":
        m = new_head(source, 5)
        freeze_body(m)
        frozen = True
        opt = torch.optim.AdamW([p for p in m.parameters() if p.requires_grad], lr=1e-2)
    elif strategy == "finetune":
        m = new_head(source, 5)
        opt = torch.optim.AdamW(m.parameters(), lr=2e-3)
    elif strategy == "finetune, body lr / 10":
        m = new_head(source, 5)
        opt = torch.optim.AdamW(two_rates(m, 2e-4, 2e-3))
    else:
        raise ValueError(strategy)
    train_steps(m, x, y, opt, steps=steps, batch=min(32, len(x)), seed=seed, frozen=frozen)
    return T.evaluate(m, target_val(dev), nn.CrossEntropyLoss(), dev)[1]
