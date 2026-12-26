"""Tests of rnn.py (Lab 11). Run: make test (or python3 test_rnn.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
from torch import nn  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import rnn as R  # noqa: E402

torch.manual_seed(0)
# 11.1, 11.2
net = nn.RNN(5, 7, batch_first=True)
x = torch.randn(3, 6, 5)
h0 = torch.randn(3, 7)
h1 = R.rnn_step(x[:, 0], h0, net.weight_ih_l0, net.weight_hh_l0, net.bias_ih_l0, net.bias_hh_l0)
check(h1.shape == (3, 7) and float(h1.detach().abs().max()) < 1, "one step: B x H, inside (-1, 1)")
out, h = R.rnn_forward(x, h0, net)
ref_out, ref_h = net(x, h0.unsqueeze(0))
check(torch.allclose(out, ref_out, atol=1e-6) and torch.allclose(h, ref_h[0], atol=1e-6),
      "the unrolled loop = nn.RNN with the same weights")

# 11.3
cell = nn.LSTMCell(5, 4)
xx, hh, cc = torch.randn(3, 5), torch.randn(3, 4), torch.randn(3, 4)
h2, c2 = R.lstm_step(xx, hh, cc, cell.weight_ih, cell.weight_hh, cell.bias_ih, cell.bias_hh)
rh, rc = cell(xx, (hh, cc))
check(torch.allclose(h2, rh, atol=1e-6) and torch.allclose(c2, rc, atol=1e-6), "lstm_step = nn.LSTMCell")

# 11.4
g_small = R.grad_norms_through_time(40, 0.5, seed=0)
g_big = R.grad_norms_through_time(40, 3.0, seed=0)
check(len(g_small) == 40 and abs(g_small[-1] - g_big[-1]) < 1e9, "one norm per step")
check(g_small[0] < 1e-6 * g_small[-1], "small recurrent weights: the gradient vanishes 40 steps back")
check(g_big[0] > 1e-3 * g_big[-1], "larger weights: it still reaches back")
g_lstm = R.grad_norms_through_time(40, 1.0, seed=0, kind="lstm")
check(len(g_lstm) == 40 and g_lstm[-1] > 0, "and for an LSTM")

# 11.5
o = torch.arange(24.0).reshape(2, 4, 3)
check(torch.equal(R.last_output(o, torch.tensor([2, 4])), torch.tensor([[3.0, 4, 5], [21, 22, 23]])),
      "the output at each row's last real position")

# 11.6
for kind in ("gru", "lstm", "rnn"):
    torch.manual_seed(1)
    m = R.SeqClassifier(20, 8, 6, kind)
    ids = torch.tensor([[3, 4, 5, 0, 0], [6, 7, 8, 9, 10]])
    lengths = torch.tensor([3, 5])
    y = m(ids, lengths)
    check(y.shape == (2,), "%s: one logit per sequence" % kind)
    ids2 = torch.tensor([[3, 4, 5, 0, 0, 0, 0], [6, 7, 8, 9, 10, 0, 0]])
    check(torch.allclose(m(ids2, lengths), y, atol=1e-6), "%s: more padding changes nothing" % kind)
    alone = m(torch.tensor([[3, 4, 5]]), torch.tensor([3]))
    check(torch.allclose(alone, y[:1], atol=1e-6), "%s: a sequence alone gives the same logit as in a batch" % kind)
report("test_rnn")
