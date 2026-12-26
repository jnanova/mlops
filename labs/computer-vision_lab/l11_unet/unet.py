"""unet.py (Lab 11): an encoder-decoder with skip connections (Ronneberger, Fischer and Brox, 2015) on ResNetS, and
the tools to see where it does better than the FCN of Lab 10.

    DecoderBlock(cin, cskip, cout)     upsample, join the skip from the encoder, two 3 x 3 convolutions
    UNetS(K, backbone)                 ResNetS as the encoder (strides 2 to 16) and three decoder blocks to stride 2
    dice_loss(logits, mask)            1 - the soft Dice of each class, averaged over the classes
    border_band(mask, width)           the labelled pixels within `width` of a pet's outline
    receptive_field(layers)            the receptive field of a chain of convolutions (kernel, stride, dilation)
"""
import os
import sys

import torch
import torch.nn.functional as F
from torch import nn

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import cv  # noqa: E402

IGNORE = cv.IGNORE


def conv_bn_relu(cin, cout):
    return nn.Sequential(nn.Conv2d(cin, cout, 3, padding=1, bias=False), nn.BatchNorm2d(cout), nn.ReLU(inplace=True))


class DecoderBlock(nn.Module):
    def __init__(self, cin, cskip, cout):
        super().__init__()
        self.conv = nn.Sequential(conv_bn_relu(cin + cskip, cout), conv_bn_relu(cout, cout))

    def forward(self, x, skip):
        """x: the coarser map (N, cin, h, w); skip: the encoder's map at twice the size (N, cskip, 2h, 2w). Upsample x
        to skip's height and width (bilinear, align_corners=False), join the two along the channels (x first), and
        apply self.conv."""
        # TODO 11.1: A decoder block with a skip
        raise NotImplementedError("TODO 11.1")


class UNetS(nn.Module):
    """Encoder: ResNetS, whose four stages give f2 (32 channels, stride 2), f4 (64, 4), f8 (128, 8), f16 (256, 16).
    Decoder: dec8 (f16 with f8 -> 128), dec4 (-> f4, 64), dec2 (-> f2, 32); a 1 x 1 convolution to K scores at
    stride 2, upsampled to the input's size."""

    def __init__(self, num_classes=2, backbone=None):
        super().__init__()
        self.backbone = backbone if backbone is not None else cv.ResNetS(20)
        self.backbone.head = nn.Identity()
        self.dec8 = DecoderBlock(256, 128, 128)
        self.dec4 = DecoderBlock(128, 64, 64)
        self.dec2 = DecoderBlock(64, 32, 32)
        self.classify = nn.Conv2d(32, num_classes, 1)

    def forward(self, x):
        """features -> dec8(f16, f8) -> dec4(., f4) -> dec2(., f2) -> classify -> F.interpolate to x's size."""
        # TODO 11.2: The U-Net
        raise NotImplementedError("TODO 11.2")


def dice_loss(logits, mask, ignore=IGNORE, eps=1.0):
    """logits (N, K, H, W), mask (N, H, W). p = softmax over the classes; y = one-hot of the mask; both set to 0 at the
    ignored pixels. For each class c, over the whole batch: Dice_c = (2 sum p_c y_c + eps) / (sum p_c + sum y_c +
    eps). Return 1 - the mean of Dice_c over the classes. (Soft: it uses probabilities, so it has gradients.)"""
    # TODO 11.3: The Dice loss
    raise NotImplementedError("TODO 11.3")


def border_band(mask, width=3):
    """mask (..., H, W) of 0 background, 1 pet, IGNORE border. R = the pixels that are not background (the pet and its
    border). Dilate R by a (2 width + 1) square max pool (stride 1, padding width) and erode it (the same max pool of
    not-R, negated); the band is dilated and not eroded, minus the ignored pixels. Return a bool tensor like mask."""
    # TODO 11.4: A band round each outline
    raise NotImplementedError("TODO 11.4")


def receptive_field(layers):
    """layers: a list of (kernel, stride, dilation), in order from the input. The receptive field r of one output
    pixel, in input pixels: start with r = 1 and jump j = 1 (the distance in input pixels between neighbouring pixels
    of the current map); for each layer, r += (kernel - 1) dilation j, then j *= stride. Return (r, j)."""
    # TODO 11.5: Receptive field
    raise NotImplementedError("TODO 11.5")
