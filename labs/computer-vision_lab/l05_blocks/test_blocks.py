"""Tests of blocks.py (Lab 5). Run: make test (or python3 test_blocks.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
from torch import nn  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import blocks as B  # noqa: E402

torch.manual_seed(5)


def nparams(m):
    return sum(p.numel() for p in m.parameters())


# 5.1
s = B.separable(16, 32, 2)
convs = [m for m in s if isinstance(m, nn.Conv2d)]
check(len(convs) == 2 and convs[0].groups == 16 and convs[0].kernel_size == (3, 3) and convs[0].stride == (2, 2),
      "first a depthwise 3 x 3 (groups = cin), with the stride")
check(convs[1].kernel_size == (1, 1) and convs[1].out_channels == 32, "then a pointwise 1 x 1 to cout channels")
check_eq(nparams(s), 16 * 9 + 16 * 32 + 2 * 16 + 2 * 32, "parameters of separable(16, 32)")
check_eq(tuple(s(torch.randn(2, 16, 20, 20)).shape), (2, 32, 10, 10), "the output shape")

# 5.2
se = B.SqueezeExcite(8, 4)
x = torch.randn(3, 8, 5, 6)
y = se(x)
check_eq(tuple(y.shape), (3, 8, 5, 6), "the shape does not change")
ratio = y / x
check(torch.allclose(ratio, ratio[:, :, :1, :1].expand_as(ratio), atol=1e-5), "one weight per channel and image")
check(ratio.min() > 0 and ratio.max() < 1, "the weights lie between 0 and 1 (a sigmoid)")
with torch.no_grad():
    se.fc2.bias.fill_(30.0)
check(torch.allclose(se(x), x, atol=1e-6), "weights near 1 leave the input as it was")
with torch.no_grad():
    se.fc2.bias.fill_(-30.0)
check(se(x).abs().max() < 1e-6, "weights near 0 switch the channels off")
se2 = B.SqueezeExcite(8, 4)
x2 = x.clone()
x2[0] = x[0].flip(-1)
check(torch.allclose(se2(x2)[0], se2(x)[0].flip(-1), atol=1e-6),
      "the weights depend on the channel means, not on where things are")

# 5.3
ir = B.InvertedResidual(32, 32, 1, 4, se=True)
check(ir.use_res, "stride 1 and cin == cout: a shortcut")
mid = 128
want = 32 * mid + 2 * mid + mid * 9 + 2 * mid + (mid * 32 + 32 + 32 * mid + mid) + mid * 32 + 2 * 32
check_eq(nparams(ir), want, "parameters of InvertedResidual(32, 32, t=4, se=True)")
check(isinstance(ir.body[-1], nn.BatchNorm2d), "it ends with batch norm and no activation (a linear bottleneck)")
check(sum(isinstance(m, nn.ReLU6) for m in ir.body) == 2, "two ReLU6")
x = torch.randn(2, 32, 14, 14)
with torch.no_grad():
    ir.body[-1].weight.zero_()
    ir.body[-1].bias.zero_()
ir.eval()
check(torch.allclose(ir(x), x), "with the last batch norm at zero, the block is the identity (the shortcut)")
ir2 = B.InvertedResidual(32, 64, 2, 6).eval()
check(not ir2.use_res and ir2(x).shape == (2, 64, 7, 7), "stride 2: no shortcut, half the size")
check(ir2(x).min() < 0, "no ReLU at the end: the output can be negative")
check_eq(sum(isinstance(m, nn.Conv2d) for m in B.InvertedResidual(16, 16, 1, 1).body), 2,
         "t = 1: no widening convolution")

# 5.4
for cin, cout, k, g, stride, hw in ((8, 16, 3, 1, 1, 10), (16, 16, 3, 16, 2, 20), (24, 48, 1, 1, 1, 7),
                                    (12, 24, 5, 3, 1, 9)):
    conv = nn.Conv2d(cin, cout, k, stride, k // 2, groups=g, bias=False)
    x = torch.randn(1, cin, hw, hw)
    ho = conv(x).shape[-1]
    p, m = B.conv_cost(cin, cout, k, g, ho, ho)
    check_eq(p, nparams(conv), "parameters of Conv2d(%d, %d, %d, groups=%d)" % (cin, cout, k, g))
    check_eq(m, B.count_macs(conv, x), "multiply-adds of Conv2d(%d, %d, %d, groups=%d) as FlopCounterMode counts"
             % (cin, cout, k, g))
check_eq(B.conv_cost(8, 16, 3, 1, 4, 4, bias=True)[0], 8 * 16 * 9 + 16, "a bias adds one number per filter")

report("test_blocks")
