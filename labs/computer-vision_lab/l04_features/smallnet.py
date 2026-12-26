"""smallnet.py (Lab 4): a small convolutional network for the pet breeds, trained from random numbers.

    small_net(num_classes)   four stages of convolution, batch norm, ReLU and max pooling (widths 32, 64, 128, 256),
                             then global average pooling, dropout and one linear layer
"""
from torch import nn


def small_net(num_classes=37, widths=(32, 64, 128, 256), dropout=0.3):
    """An nn.Sequential: for each width w in turn, Conv2d(c_in, w, 3, padding=1, bias=False) (no bias: the batch
    norm that follows has its own), BatchNorm2d(w), ReLU, MaxPool2d(2); c_in starts at 3 (red, green, blue). Then
    AdaptiveAvgPool2d(1), Flatten, Dropout(dropout), Linear(widths[-1], num_classes). Each stage halves the height
    and the width: a 96 x 96 image leaves the last stage as 256 maps of 6 x 6."""
    # TODO 4.7: A small network from scratch
    raise NotImplementedError("TODO 4.7")
