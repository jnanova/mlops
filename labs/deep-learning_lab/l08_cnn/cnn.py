"""cnn.py (Lab 8): two convolutional networks for Fashion-MNIST, and two ways to see what a trained network looks
at.

    LeNet()                     conv 5 x 5 (6), pool, conv 5 x 5 (16), pool, three linear layers: LeCun's design
                                of 1998 with ReLU and max pooling
    BasicBlock(c_in, c_out, stride)   the residual block of ResNet: two 3 x 3 convolutions with batch norm, and a
                                shortcut that adds the input (through a 1 x 1 convolution when the shape changes)
    SmallResNet(widths)         a stem, one BasicBlock per width (the later ones halve the size), global average
                                pooling and a linear layer
    saliency(model, x, cls)     |d logit / d pixel|: which pixels would change the score of the class most
    grad_cam(model, layer, x, cls)    Grad-CAM: the feature maps of a layer weighted by the mean of their gradients
    test_once(model, dev)       the accuracy and the confusion matrix on the 10,000 test images (given; once)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
from torch import nn  # noqa: E402
import torch.nn.functional as F  # noqa: E402

import dl  # noqa: E402
import images  # noqa: E402


class LeNet(nn.Module):
    """self.features = Sequential(Conv2d(1, 6, 5, padding=2), ReLU, MaxPool2d(2), Conv2d(6, 16, 5), ReLU,
    MaxPool2d(2)), giving 16 x 5 x 5; self.classifier = Sequential(Flatten, Linear(400, 120), ReLU, Linear(120, 84),
    ReLU, Linear(84, 10)). forward: classifier(features(x))."""
    # TODO 8.1: A LeNet-style network
    def __init__(self):
        super().__init__()
        raise NotImplementedError("TODO 8.1")


class BasicBlock(nn.Module):
    """main path: Conv2d(c_in, c_out, 3, stride, padding=1, bias=False), BatchNorm2d, ReLU, Conv2d(c_out, c_out, 3,
    padding=1, bias=False), BatchNorm2d. Shortcut: the input itself if stride == 1 and c_in == c_out, else
    Sequential(Conv2d(c_in, c_out, 1, stride, bias=False), BatchNorm2d(c_out)). Output: relu(main + shortcut).
    (No bias before a batch norm: the norm's beta does that job.)"""
    # TODO 8.2: The residual block
    def __init__(self, c_in, c_out, stride=1):
        super().__init__()
        raise NotImplementedError("TODO 8.2")


class SmallResNet(nn.Module):
    """stem: Conv2d(1, widths[0], 3, padding=1, bias=False), BatchNorm2d, ReLU. Then self.blocks, a Sequential with
    one BasicBlock per width: the first with stride 1 (widths[0] -> widths[0]), each later one with stride 2 from the
    previous width. Then AdaptiveAvgPool2d(1), Flatten and Linear(widths[-1], n_classes) as self.head."""
    # TODO 8.3: A small ResNet
    def __init__(self, widths=(16, 32, 64), n_classes=10):
        super().__init__()
        raise NotImplementedError("TODO 8.3")


def saliency(model, x, cls):
    """model.eval(); a copy of x (N x 1 x 28 x 28) that requires grad; the sum over the batch of the logit of class
    cls[n] for image n (gather); backward; return |grad| of the copy, N x 28 x 28 (drop the channel axis)."""
    # TODO 8.4: A saliency map
    raise NotImplementedError("TODO 8.4")


def grad_cam(model, layer, x, cls):
    """Grad-CAM (Selvaraju and others, 2017). Register a forward hook on layer that keeps its output A (N x K x h x
    w) and calls A.retain_grad(); run the model (eval mode); backward from the sum of the logits of cls; remove the
    hook. The weight of each map is alpha_k = the mean of dA_k over its h x w positions; the map is
    relu(sum over k of alpha_k A_k), N x h x w. Upsample it to the size of x (F.interpolate, mode "bilinear",
    align_corners=False) and divide each map by its maximum (if above 0). Return N x 28 x 28, without gradients."""
    # TODO 8.5: Grad-CAM with a forward hook
    raise NotImplementedError("TODO 8.5")


@torch.no_grad()
def test_once(model, dev):
    """Given: the accuracy and the confusion matrix on the test images. Run it once, on the final network: a test
    set that is looked at more than once becomes another validation set."""
    model.eval()
    x, y = dl.fashion("test")
    pred = torch.cat([model(images.normalise(x[i:i + 1000]).to(dev)).argmax(1).cpu() for i in range(0, len(x), 1000)])
    C = torch.bincount(10 * y + pred, minlength=100).reshape(10, 10)
    return (pred == y).float().mean().item(), C
