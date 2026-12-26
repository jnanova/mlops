"""blocks.py (Lab 5): the blocks of MobileNet and EfficientNet, and what they cost.

    separable(cin, cout, stride)             a depthwise 3 x 3 convolution, then a pointwise 1 x 1 convolution
    SqueezeExcite(c, r)                      a weight between 0 and 1 for each channel, computed from the whole image
    InvertedResidual(cin, cout, stride, t)   MobileNetV2's block: widen by t, depthwise 3 x 3, (squeeze-and-
                                             excitation), narrow again with no activation; a shortcut when it fits
    conv_cost(cin, cout, k, groups, h, w)    the parameters and multiply-adds of one convolution, by hand
    count_macs(model, x)                     multiply-adds measured by torch.utils.flop_counter
    latency(model, x, repeats)               the median time of one forward pass, in milliseconds
"""
import time

import torch
from torch import nn
from torch.utils.flop_counter import FlopCounterMode


def separable(cin, cout, stride=1):
    """nn.Sequential of: Conv2d(cin, cin, 3, stride, padding 1, groups=cin, no bias) (each channel filtered on its
    own: "depthwise"), BatchNorm2d(cin), ReLU, Conv2d(cin, cout, 1, no bias) (mixing the channels at each pixel:
    "pointwise"), BatchNorm2d(cout), ReLU."""
    # TODO 5.1: A depthwise-separable convolution
    raise NotImplementedError("TODO 5.1")


class SqueezeExcite(nn.Module):
    """Squeeze-and-excitation (Hu, Shen and Sun, 2018): squeeze each channel to one number (its mean over the
    positions), pass the c numbers through a bottleneck of c // r with ReLU (fc1, 1 x 1 convolutions acting on
    1 x 1 maps), then c numbers through a sigmoid (fc2), and multiply each channel of the input by its number."""

    def __init__(self, c, r=4):
        super().__init__()
        self.fc1 = nn.Conv2d(c, max(1, c // r), 1)
        self.fc2 = nn.Conv2d(max(1, c // r), c, 1)

    def forward(self, x):
        """x: (N, C, H, W). Return x times the weights of its channels, (N, C, H, W)."""
        # TODO 5.2: Squeeze, excite, rescale
        raise NotImplementedError("TODO 5.2")


class InvertedResidual(nn.Module):
    """MobileNetV2's block (Sandler and others, 2018), with optional squeeze-and-excitation as in MobileNetV3."""

    def __init__(self, cin, cout, stride=1, t=4, se=False):
        """self.body = nn.Sequential of: (when t > 1) Conv2d(cin, t cin, 1, no bias), BatchNorm2d, ReLU6; then
        Conv2d(t cin, t cin, 3, stride, padding 1, groups=t cin, no bias), BatchNorm2d, ReLU6; then (when se)
        SqueezeExcite(t cin); then Conv2d(t cin, cout, 1, no bias), BatchNorm2d(cout) and NO activation (a
        "linear bottleneck": a ReLU on few channels would throw information away). self.use_res: True when the
        input can be added to the output (stride 1 and cin == cout)."""
        super().__init__()
        # TODO 5.3: The inverted residual block
        self.body, self.use_res = None, False
        raise NotImplementedError("TODO 5.3")

    def forward(self, x):
        y = self.body(x)
        return x + y if self.use_res else y


def conv_cost(cin, cout, k, groups=1, h_out=1, w_out=1, bias=False):
    """(parameters, multiply-adds) of Conv2d(cin, cout, k, groups=groups, bias=bias) whose output is h_out x w_out.
    Each of the cout filters sees cin / groups channels through a k x k window: that many weights, used once at
    each output position (a bias adds one number per filter, and no multiplication)."""
    # TODO 5.4: The cost of a convolution, by hand
    raise NotImplementedError("TODO 5.4")


def count_macs(model, x):
    """Multiply-adds of model(x), as counted by PyTorch's FlopCounterMode (which counts 2 floating-point
    operations, a multiplication and an addition, for each multiply-add; only matrix products and convolutions)."""
    with torch.no_grad(), FlopCounterMode(display=False) as fc:
        model(x)
    return fc.get_total_flops() // 2


@torch.no_grad()
def latency(model, x, repeats=30, warmup=5):
    """The median time of model(x) in milliseconds, after warmup passes (the first passes are slow: memory is
    allocated, and the library picks its algorithms)."""
    model.eval()
    for _ in range(warmup):
        model(x)
    times = []
    for _ in range(repeats):
        t0 = time.perf_counter()
        model(x)
        times.append(time.perf_counter() - t0)
    return 1000 * sorted(times)[len(times) // 2]
