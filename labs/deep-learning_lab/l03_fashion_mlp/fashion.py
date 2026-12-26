"""fashion.py (Lab 3): Fashion-MNIST, 70,000 grey images of 28 x 28 pixels in ten classes of clothes and shoes,
classified by a multilayer perceptron; the habits that make deep learning work: try one batch first, count the
parameters, time the device honestly, and look at the mistakes.

    pixel_stats(x)                   (mean, sd) of all the pixels of uint8 images, on the scale 0 to 1
    normalise(x, mean, sd)           uint8 N x 28 x 28 -> float32 N x 1 x 28 x 28, standardised
    make_loaders(batch, seed)        (train, val) DataLoaders of the 50,000 training and 10,000 validation images
    mlp(depth, width)                Flatten, then depth times (Linear, ReLU), then Linear to 10 logits
    overfit_one_batch(model, xb, yb, steps, lr)   train on one batch only; the list of its losses
    images_per_second(model, loader, dev, batches)   the speed of training steps on dev, timed honestly
    predict(model, x, dev, batch)    the predicted class of every image of x
    confusion(y, yhat, k)            the k x k table: row = the true class, column = the predicted class
"""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
from torch import nn  # noqa: E402
from torch.utils.data import DataLoader, TensorDataset  # noqa: E402

import dl  # noqa: E402


def pixel_stats(x):
    """x: uint8 images. Return (mean, sd) of x / 255 over every pixel, as two Python floats (sd with
    torch.std's default)."""
    # TODO 3.1: The statistics of the pixels
    raise NotImplementedError("TODO 3.1")


def normalise(x, mean, sd):
    """((x / 255) - mean) / sd as float32, with a channel axis added: N x 28 x 28 becomes N x 1 x 28 x 28
    (unsqueeze(1)), the shape that convolutional layers will want."""
    # TODO 3.2: Normalised images with a channel axis
    raise NotImplementedError("TODO 3.2")


def make_loaders(batch=128, seed=0):
    """The mean and sd from the training images only (pixel_stats of dl.fashion("train")); TensorDatasets of the
    normalised train and val images with their labels; a DataLoader for each: the training one shuffled with
    generator=torch.Generator().manual_seed(seed), the validation one in order with batches of 1,000."""
    # TODO 3.3: The loaders: statistics from the training images only
    raise NotImplementedError("TODO 3.3")


def mlp(depth, width):
    """nn.Sequential: nn.Flatten() (N x 1 x 28 x 28 -> N x 784), then depth hidden layers, each nn.Linear and
    nn.ReLU, of width units, then nn.Linear(width, 10). depth = 0 means one Linear(784, 10)."""
    # TODO 3.4: A perceptron of any depth and width
    raise NotImplementedError("TODO 3.4")


def overfit_one_batch(model, xb, yb, steps=200, lr=1e-3):
    """The first test of any new network: it must be able to learn one batch by heart. Adam with this lr; steps
    times: logits, cross-entropy, zero_grad, backward, step. Return the list of the steps' losses (floats)."""
    # TODO 3.5: Overfit one batch
    raise NotImplementedError("TODO 3.5")


def images_per_second(model, loader, dev, batches=20):
    """Move the model to dev; a fresh SGD optimiser (lr 0.01). Do 3 training steps first, untimed (the first steps
    are slow: memory is allocated, kernels are chosen). Then dl.sync(dev), start the clock, do `batches` training
    steps (moving each batch to dev inside the timing), dl.sync(dev), stop the clock. Return the number of images
    divided by the seconds."""
    # TODO 3.6: Images per second, timed honestly
    raise NotImplementedError("TODO 3.6")


@torch.no_grad()
def predict(model, x, dev, batch=1000):
    """model.eval(); in slices of batch images moved to dev, the argmax of the logits; one LongTensor on the CPU."""
    # TODO 3.7: Predictions in batches
    raise NotImplementedError("TODO 3.7")


def confusion(y, yhat, k=10):
    """C[i, j] = the number of images of class i predicted as j, without a loop: torch.bincount of k * y + yhat,
    with minlength k * k, reshaped to k x k."""
    # TODO 3.8: The confusion matrix, with one bincount
    raise NotImplementedError("TODO 3.8")
