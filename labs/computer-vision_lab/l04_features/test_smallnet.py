"""Tests of smallnet.py (Lab 4). Run: make test (or python3 test_smallnet.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
from torch import nn  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import smallnet as S  # noqa: E402

torch.manual_seed(4)
net = S.small_net(37)
check(isinstance(net, nn.Sequential), "an nn.Sequential")
convs = [m for m in net if isinstance(m, nn.Conv2d)]
check_eq([c.out_channels for c in convs], [32, 64, 128, 256], "the widths of the four convolutions")
check(all(c.bias is None and c.kernel_size == (3, 3) and c.padding == (1, 1) for c in convs),
      "3 x 3 convolutions, padding 1, no bias")
check_eq(sum(isinstance(m, nn.MaxPool2d) for m in net), 4, "four poolings")
check_eq(sum(isinstance(m, nn.BatchNorm2d) for m in net), 4, "four batch norms")
n = sum(p.numel() for p in net.parameters())
want = (3 * 32 + 32 * 64 + 64 * 128 + 128 * 256) * 9 + 2 * (32 + 64 + 128 + 256) + 256 * 37 + 37
check_eq(n, want, "the number of parameters")
x = torch.randn(2, 3, 96, 96)
check_eq(tuple(net(x).shape), (2, 37), "two images in, 37 scores each out")
check_eq(tuple(net[:-4](x).shape), (2, 256, 6, 6), "the last stage leaves 256 maps of 6 x 6")
check_eq(tuple(S.small_net(2)(torch.randn(3, 3, 64, 80)).shape), (3, 2), "any size that four halvings can take")
net.eval()
check(torch.equal(net(x), net(x)), "in eval mode, no dropout: the same scores twice")

report("test_smallnet")
