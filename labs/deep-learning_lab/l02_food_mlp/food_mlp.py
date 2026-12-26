"""food_mlp.py (Lab 2): NOVA group 4 (ultra-processed) from the seven nutrients, as in Lab 13 of
Advanced Machine Learning, now with the parts that every PyTorch program is made of.

    fit_stats(df)                      the mean and standard deviation of log(1 + nutrient), from the training rows
    features(df, stats)                (X, y): 14 features (7 standardised nutrients, gaps filled with 0, and 7
                                       flags for a gap) as float32, and y = 1.0 for NOVA 4
    FoodTable(df, stats)               a torch Dataset of those rows: len(ds), ds[i] -> (x, y)
    MLP(d_in, hidden)                  an nn.Module: Linear and ReLU for each size in hidden, then Linear to one
                                       logit; hidden=() gives logistic regression
    train_epoch(model, loader, opt, loss_fn, dev)      one pass over the training data; the mean loss
    evaluate(model, loader, loss_fn, dev)              (mean loss, accuracy), in evaluation mode, no gradients
    fit(model, train, val, opt, loss_fn, dev, epochs)  the loop over epochs; the history; the best weights kept
    save(model, path) / load(path)     a checkpoint: the weights and what is needed to build the network again
    tables()                           (train, val) DataFrames of the products with a NOVA group (given)
"""
import copy
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import torch  # noqa: E402
from torch import nn  # noqa: E402
from torch.utils.data import Dataset  # noqa: E402

import dl  # noqa: E402

NUTRIENTS = dl.NUTRIENTS


def tables():
    """Given: the training and validation products that have a NOVA group (the test set stays locked)."""
    df = dl.food()
    df = df[df["nova_group"].notna()]
    return dl.food_split(df, "train"), dl.food_split(df, "val")


def fit_stats(df):
    """L = log(1 + the NUTRIENTS columns), a float64 array with NaN for gaps. Return (mean, sd) of the columns of L
    over the values that are given (np.nanmean, np.nanstd with ddof=0), each an array of 7."""
    # TODO 2.1: Statistics of the training rows
    raise NotImplementedError("TODO 2.1")


def features(df, stats):
    """Z = (log(1 + nutrients) - mean) / sd with the training statistics; M = 1.0 where a nutrient is missing, else
    0.0; then Z = 0 where it is missing (the training mean). X = the 7 columns of Z followed by the 7 of M, as a
    float32 tensor; y = 1.0 where nova_group is 4, else 0.0, a float32 tensor."""
    # TODO 2.2: The features: standardised, filled, flagged
    raise NotImplementedError("TODO 2.2")


class FoodTable(Dataset):
    """A Dataset needs two methods: __len__ (the number of rows) and __getitem__(i) (row i as (x, y)). Build X and
    y once, with features(df, stats), in __init__."""
    # TODO 2.3: A Dataset: the length and one row
    def __init__(self, df, stats):
        raise NotImplementedError("TODO 2.3")


class MLP(nn.Module):
    """For each h in hidden: nn.Linear(previous size, h) then nn.ReLU(); then nn.Linear(previous size, 1). Keep the
    layers in one nn.Sequential called self.net (so that PyTorch finds their parameters), and keep
    self.config = dict(d_in=d_in, hidden=tuple(hidden)) (step 2.8 saves it). forward(x) returns the logits as a flat
    vector (one number per row): reshape(-1)."""
    # TODO 2.4: The network as an nn.Module
    def __init__(self, d_in, hidden=(64, 64)):
        super().__init__()
        raise NotImplementedError("TODO 2.4")


def train_epoch(model, loader, opt, loss_fn, dev):
    """model.train(); for each batch (x, y) of loader: move both to dev, compute the logits and the loss, then
    opt.zero_grad(), loss.backward(), opt.step(). Return the mean loss over the rows: add loss.item() * len(y) and
    divide by the number of rows."""
    # TODO 2.5: One epoch of training
    raise NotImplementedError("TODO 2.5")


@torch.no_grad()
def evaluate(model, loader, loss_fn, dev):
    """model.eval(); the mean loss over the rows, and the accuracy: a logit above 0 means class 1. Return
    (loss, accuracy) as two floats. The decorator @torch.no_grad() above already turns gradients off."""
    # TODO 2.6: Evaluation: no gradients, evaluation mode
    raise NotImplementedError("TODO 2.6")


def fit(model, train, val, opt, loss_fn, dev, epochs):
    """For each epoch 1 .. epochs: train_epoch, then evaluate on val; append dict(epoch=, train_loss=, val_loss=,
    val_acc=) to a history. Keep a copy (copy.deepcopy) of model.state_dict() whenever val_loss is the lowest so
    far, and load it into the model at the end. Return the history."""
    # TODO 2.7: The loop over epochs, keeping the best weights
    raise NotImplementedError("TODO 2.7")


def save(model, path):
    """torch.save a dict with the model's config (model.config) and its state_dict to path."""
    # TODO 2.8: Save a checkpoint
    raise NotImplementedError("TODO 2.8")


def load(path):
    """torch.load the dict (weights_only=True is enough: it holds only numbers, tuples and tensors), build
    MLP(**config), load the state_dict into it, and return it in evaluation mode."""
    # TODO 2.9: Load a checkpoint and build the network again
    raise NotImplementedError("TODO 2.9")
