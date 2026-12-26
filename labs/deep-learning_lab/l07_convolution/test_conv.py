"""Tests of conv.py (Lab 7). Run: make test (or python3 test_conv.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import conv as C  # noqa: E402

torch.manual_seed(0)
# 7.1
check_eq([C.out_size(28, 5, 1, 2), C.out_size(28, 3, 2, 1), C.out_size(7, 3, 1, 0), C.out_size(32, 2, 2, 0)],
         [28, 14, 5, 16], "four output sizes")

x = torch.randn(2, 3, 9, 8, dtype=torch.float64)
w = torch.randn(4, 3, 3, 3, dtype=torch.float64)
b = torch.randn(4, dtype=torch.float64)
for s, p in ((1, 0), (1, 1), (2, 1)):
    ref = F.conv2d(x, w, b, stride=s, padding=p)
    # 7.2
    check(torch.allclose(C.conv2d_loops(x, w, b, s, p), ref), "loops = F.conv2d (stride %d, padding %d)" % (s, p))
    # 7.3, 7.4
    check(torch.allclose(C.im2col(x, 3, s, p), F.unfold(x, 3, padding=p, stride=s)), "im2col = F.unfold (%d, %d)" % (s, p))
    check(torch.allclose(C.conv2d_im2col(x, w, b, s, p), ref), "im2col and a product = F.conv2d (%d, %d)" % (s, p))
check(torch.allclose(C.conv2d_im2col(x, w, None, 1, 1), F.conv2d(x, w, None, padding=1)), "without a bias")

# 7.5
z = torch.randn(3, 2, 8, 6)
check(torch.equal(C.maxpool2d(z, 2), F.max_pool2d(z, 2)), "max pooling = F.max_pool2d")

# 7.6
check_eq(C.receptive_field([(3, 1), (3, 1)]), (5, 1), "two 3 x 3 layers see 5 x 5")
check_eq(C.receptive_field([(5, 1), (2, 2), (5, 1), (2, 2)]), (16, 4), "LeNet-like: 16 pixels, jump 4")
check_eq(C.receptive_field([(7, 2), (3, 2), (3, 1), (3, 1)]), (27, 4), "a ResNet stem and two layers")

# 7.7
check_eq(C.conv_cost(3, 64, 3, 32, 32), (1792, 1769472), "64 kernels of 3 x 3 x 3 on a 32 x 32 output")
check_eq(C.conv_cost(64, 64, 1, 8, 8, bias=False), (4096, 262144), "a 1 x 1 convolution without bias")

# 7.8
xx = torch.randn(2, 3, 7, 7, dtype=torch.float64)
ww = torch.randn(5, 3, 3, 3, dtype=torch.float64, requires_grad=True)
y = F.conv2d(xx, ww, stride=2, padding=1)
g = torch.randn_like(y)
(y * g).sum().backward()
check(torch.allclose(C.weight_grad(xx, g, 3, 2, 1), ww.grad), "dL/dW = autograd's gradient")
report("test_conv")
