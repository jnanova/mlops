"""optim.py (Lab 6): the optimisers of Advanced Machine Learning, now as PyTorch optimisers that any model can use,
and the tools that make training large networks work: a learning-rate range test, warm-up with a cosine decay,
gradient clipping, mixed precision and gradient accumulation.

    SGDMomentum(params, lr, momentum, weight_decay)   torch.optim.SGD's rule, written out
    AdamW(params, lr, betas, eps, weight_decay)       torch.optim.AdamW's rule, written out
    lr_range_test(model, loader, lr_min, lr_max, steps)   the loss as the learning rate grows step by step
    warmup_cosine(step, warmup, total)                the factor of the learning rate at a step
    clip_by_norm(params, max_norm)                    gradient clipping by the global norm, as clip_grad_norm_
    accumulated_grads(model, x, y, k)                 the gradients of k micro-batches added: those of the
                                                      whole batch
    train_epoch_bf16(model, loader, opt, dev)         one epoch with the forward pass in bfloat16 (autocast)
"""
import math

import torch
from torch import nn


class SGDMomentum(torch.optim.Optimizer):
    """For each parameter p with a gradient g (in torch.no_grad()): if weight_decay, g = g + weight_decay * p (L2
    decay folded into the gradient); the velocity buf (self.state[p]["buf"]) is g the first time, then
    momentum * buf + g; p = p - lr * buf. This is exactly torch.optim.SGD with dampening 0 and nesterov False."""
    # TODO 6.1: SGD with momentum, as a PyTorch optimiser
    def __init__(self, params, lr=0.01, momentum=0.9, weight_decay=0.0):
        super().__init__(params, dict(lr=lr, momentum=momentum, weight_decay=weight_decay))
    
    def step(self):
        raise NotImplementedError("TODO 6.1")


class AdamW(torch.optim.Optimizer):
    """For each parameter p with a gradient g, with t its step count (from 1): first p = p * (1 - lr *
    weight_decay) (decoupled decay, applied to the weights, not to the gradient); m = b1 m + (1 - b1) g;
    v = b2 v + (1 - b2) g^2; mhat = m / (1 - b1^t); vhat = v / (1 - b2^t); p = p - lr * mhat / (sqrt(vhat) + eps).
    Keep t, m and v in self.state[p]. This is torch.optim.AdamW."""
    # TODO 6.2: AdamW, as a PyTorch optimiser
    def __init__(self, params, lr=1e-3, betas=(0.9, 0.999), eps=1e-8, weight_decay=0.01):
        super().__init__(params, dict(lr=lr, betas=betas, eps=eps, weight_decay=weight_decay))
    
    def step(self):
        raise NotImplementedError("TODO 6.2")


def lr_range_test(model, loader, lr_min=1e-6, lr_max=1.0, steps=100, beta=0.9):
    """One pass of steps mini-batches (start again from the loader's beginning if it runs out) with SGD (momentum
    0.9) whose rate grows geometrically from lr_min to lr_max: lr_i = lr_min * (lr_max / lr_min) ** (i / (steps -
    1)). Record each step's lr and the smoothed loss s = beta s + (1 - beta) loss, divided by 1 - beta^(i + 1) (as
    Adam corrects its m). Stop early if the smoothed loss exceeds 4 times the smallest seen. Return (lrs,
    losses), two lists. Train a copy of the model, not the model itself (copy.deepcopy)."""
    # TODO 6.3: The learning-rate range test
    raise NotImplementedError("TODO 6.3")


def warmup_cosine(step, warmup, total):
    """The factor that multiplies the base learning rate at a step (0, 1, ...): (step + 1) / warmup during the first
    warmup steps (a straight line up to 1); then 0.5 (1 + cos(pi * progress)) with progress = (step - warmup) /
    (total - warmup), down to 0 at step total; 0 after that. Use it with torch.optim.lr_scheduler.LambdaLR."""
    # TODO 6.4: Warm-up, then a cosine decay
    raise NotImplementedError("TODO 6.4")


@torch.no_grad()
def clip_by_norm(params, max_norm):
    """The global norm N = sqrt of the sum over every gradient of the sum of its squares. If N > max_norm, multiply
    every gradient by max_norm / (N + 1e-6). Return N (a float), as torch.nn.utils.clip_grad_norm_ returns it."""
    # TODO 6.5: Gradient clipping by the global norm
    raise NotImplementedError("TODO 6.5")


def accumulated_grads(model, x, y, k):
    """Split the batch (x, y) into k equal micro-batches (torch.chunk); model.zero_grad(); for each micro-batch,
    (cross-entropy / k).backward(), so that the gradients add up. Return a list of a clone of each parameter's
    .grad. With the mean loss, the result equals the gradient of the whole batch at once."""
    # TODO 6.6: Gradient accumulation
    raise NotImplementedError("TODO 6.6")


def train_epoch_bf16(model, loader, opt, dev):
    """Like train.train_epoch, with the forward pass and the loss inside
    torch.autocast(device_type=dev.type, dtype=torch.bfloat16). The weights, the gradients and the optimiser stay
    in float32; bfloat16 has the range of float32, so no loss scaling is needed (float16 would need it). Return
    the mean loss."""
    # TODO 6.7: One epoch in bfloat16 mixed precision
    raise NotImplementedError("TODO 6.7")
