"""train.py: the training loop of the lab, given from Lab 3 on. It is the loop you write yourself in Lab 2
(steps 2.5 to 2.7), with two additions: optional gradient clipping and a learning-rate scheduler stepped after
every batch.

    train_epoch(model, loader, opt, loss_fn, dev, clip=None, sched=None)   one pass over loader; the mean loss
    evaluate(model, loader, loss_fn, dev)          (mean loss, accuracy) in evaluation mode, without gradients
    fit(model, train, val, opt, loss_fn, dev, epochs, clip=None, sched=None, log=print, keep_best=True)
                                                   trains for epochs; returns the history (a list of dicts with
                                                   epoch, train_loss, val_loss, val_acc, seconds) and, with
                                                   keep_best, leaves the model with its best weights (lowest val_loss)
    accuracy(logits, y)                            the share of right answers: argmax for several classes, logit > 0
                                                   for one output
"""
import copy
import time

import torch


def _to(batch, dev):
    return [b.to(dev, non_blocking=True) for b in batch]


def accuracy(logits, y):
    if logits.dim() == 1 or logits.shape[-1] == 1:
        pred = (logits.reshape(-1) > 0).to(y.dtype)
        return (pred == y.reshape(-1)).float().mean().item()
    return (logits.argmax(-1) == y).float().mean().item()


def train_epoch(model, loader, opt, loss_fn, dev, clip=None, sched=None):
    model.train()
    total, n = 0.0, 0
    for batch in loader:
        *xs, y = _to(batch, dev)
        out = model(*xs)
        loss = loss_fn(out, y)
        opt.zero_grad(set_to_none=True)
        loss.backward()
        if clip is not None:
            torch.nn.utils.clip_grad_norm_(model.parameters(), clip)
        opt.step()
        if sched is not None:
            sched.step()
        total += loss.item() * len(y)
        n += len(y)
    return total / n


@torch.no_grad()
def evaluate(model, loader, loss_fn, dev):
    model.eval()
    total, right, n = 0.0, 0.0, 0
    for batch in loader:
        *xs, y = _to(batch, dev)
        out = model(*xs)
        total += loss_fn(out, y).item() * len(y)
        right += accuracy(out, y) * len(y)
        n += len(y)
    return total / n, right / n


def fit(model, train, val, opt, loss_fn, dev, epochs, clip=None, sched=None, log=print, keep_best=True):
    hist, best, best_loss = [], None, float("inf")
    for e in range(1, epochs + 1):
        t0 = time.perf_counter()
        tl = train_epoch(model, train, opt, loss_fn, dev, clip=clip, sched=sched)
        vl, va = evaluate(model, val, loss_fn, dev)
        secs = time.perf_counter() - t0
        hist.append(dict(epoch=e, train_loss=tl, val_loss=vl, val_acc=va, seconds=secs))
        if log:
            log("epoch %2d  train loss %.4f  val loss %.4f  val acc %.4f  (%.1f s)" % (e, tl, vl, va, secs))
        if vl < best_loss:
            best_loss, best = vl, copy.deepcopy(model.state_dict())
    if keep_best and best is not None:
        model.load_state_dict(best)
    return hist
