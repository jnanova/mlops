"""initnorm.py (Lab 4): what happens to the signal in a deep network, and the two cures of this unit: a good
initialisation and normalisation.

    init_linear(layer, scheme)       set the weights of an nn.Linear by a named scheme, biases to 0
    deep_mlp(depth, width, act, scheme, norm)  Flatten, depth hidden layers (Linear [, norm], act), Linear to 10
    activation_sds(model, x)         the standard deviation of the output of every activation, in order
    grad_sds(model, x, y)            the standard deviation of the gradient of every Linear's weight, in order
    BatchNorm1dByHand(d)             batch normalisation written out: training and evaluation modes, running
                                     statistics, as nn.BatchNorm1d does it
    layer_norm(x, gamma, beta, eps)  layer normalisation of the last axis, as F.layer_norm does it
"""
import math

import torch
from torch import nn

ACTS = {"tanh": nn.Tanh, "relu": nn.ReLU}
SCHEMES = ("normal1", "small", "xavier", "he")


def init_linear(layer, scheme):
    """W is out x in (fan_in = in, fan_out = out). Fill layer.weight, inside torch.no_grad(), with normal values of
    standard deviation: "normal1" 1; "small" 0.01; "xavier" sqrt(2 / (fan_in + fan_out)); "he" sqrt(2 / fan_in).
    Set the bias to 0. Use layer.weight.normal_(0, sd) and layer.bias.zero_(). Raise ValueError for another name."""
    # TODO 4.1: Four ways to start the weights
    raise NotImplementedError("TODO 4.1")


def deep_mlp(depth, width=256, act="relu", scheme="he", norm=None):
    """nn.Sequential: Flatten; then depth times: Linear(previous, width) initialised by init_linear(scheme), then
    nn.BatchNorm1d(width) if norm == "batch" or nn.LayerNorm(width) if norm == "layer", then ACTS[act](); last,
    Linear(width, 10) with the same scheme. The input has 784 features."""
    # TODO 4.2: A deep perceptron with a chosen start and normalisation
    raise NotImplementedError("TODO 4.2")


@torch.no_grad()
def activation_sds(model, x):
    """Run x through the layers of the nn.Sequential one at a time (for layer in model: x = layer(x)), and after
    every nn.Tanh or nn.ReLU append x.std().item(). Return the list (one value per hidden layer)."""
    # TODO 4.3: The spread of the activations, layer by layer
    raise NotImplementedError("TODO 4.3")


def grad_sds(model, x, y):
    """model.zero_grad(); the cross-entropy of model(x) against y; backward; then, for every nn.Linear of the model
    in order, the standard deviation of its weight's gradient. Return the list (one value per Linear, the output
    layer last)."""
    # TODO 4.4: The spread of the gradients, layer by layer
    raise NotImplementedError("TODO 4.4")


class BatchNorm1dByHand(nn.Module):
    """x is N x d. Parameters gamma (ones) and beta (zeros) of size d; buffers running_mean (zeros) and running_var
    (ones), made with self.register_buffer, so that they move with the model and are saved, but are not learnt.
    Training mode: mu and var of the batch (var with unbiased=False) normalise x: (x - mu) / sqrt(var + eps), then
    gamma * xhat + beta; and, without gradients, running_mean = (1 - momentum) running_mean + momentum mu and
    running_var = (1 - momentum) running_var + momentum var_unbiased (the unbiased variance, n / (n - 1) times var).
    Evaluation mode: the running statistics take the place of mu and var."""
    # TODO 4.5: Batch normalisation by hand
    def __init__(self, d, eps=1e-5, momentum=0.1):
        super().__init__()
        raise NotImplementedError("TODO 4.5")


def layer_norm(x, gamma, beta, eps=1e-5):
    """Normalise each row (the last axis) with its own mean and variance (unbiased=False), then gamma * xhat + beta.
    The same in training and in evaluation: no running statistics."""
    # TODO 4.6: Layer normalisation by hand
    raise NotImplementedError("TODO 4.6")
