"""Tests of service.py (Lab 1). Run: make test (or python3 test_service.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import torch  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import sec  # noqa: E402
import service as S  # noqa: E402

sec.seed(1)
sec.threads(1)

# 1.1
z = np.array([0.0, 2.0, 1.0, -1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 3.0])
check_eq(S.answer(z, "label"), 9, "label of the largest logit")
check(isinstance(S.answer(z, "label"), int), "the label is a Python int")
top = S.answer(z, "topk", k=3)
check_eq([c for c, _ in top], [9, 1, 2], "top-3 classes, most likely first")
p = S.softmax(z)
check(abs(top[0][1] - p[9]) < 1e-12 and isinstance(top[0][1], float), "top-k probabilities are floats of the softmax")
r = S.answer(z, "rounded", digits=2)
check(len(r) == 10 and r[9] == round(float(p[9]), 2), "rounded: ten probabilities to 2 decimals")
check(abs(sum(S.answer(np.zeros(10), "rounded", digits=3)) - 1.0) < 1e-9, "equal logits: ten times 0.1")

# 1.2
b = S.TokenBucket(capacity=3, rate=1.0)
got = [b.allow(0.0) for _ in range(5)]
check_eq(got, [True, True, True, False, False], "a full bucket of 3 lets 3 queries through at once")
check(b.allow(1.0), "one second later one token has come back")
check(not b.allow(1.5), "half a token is not enough")
check(b.allow(2.0), "at t = 2 a whole token is there again")
b2 = S.TokenBucket(capacity=2, rate=1.0)
b2.allow(0.0)
check(b2.allow(100.0) and b2.allow(100.0) and not b2.allow(100.0), "the bucket never holds more than its capacity")

# 1.3


class Fixed(torch.nn.Module):
    def forward(self, x):                                  # logits: class 3 wins by the image's mean
        out = torch.zeros(x.shape[0], 10)
        out[:, 3] = x.flatten(1).mean(1) * 10
        return out


svc = S.Service(Fixed(), mode="label", capacity=2, rate=0.5)
x = torch.full((1, 28, 28), 0.5)
check_eq(svc.query("alice", x, 0.0), 3, "the service answers with the model's label")
svc.query("alice", x, 0.0)
check(svc.query("alice", x, 0.0) is None, "the third query at once is refused")
check(svc.query("bob", x, 0.0) == 3, "each client has its own bucket")
check_eq(svc.counts, {"alice": 2, "bob": 1}, "counts of queries that ran")
check_eq(len(svc.log), 4, "every query is logged, refused ones too")
check_eq([e[3] for e in svc.log], [True, True, False, True], "the log records whether each query ran")
import hashlib  # noqa: E402
want = hashlib.sha256(np.full((1, 28, 28), 128, dtype=np.uint8).tobytes()).hexdigest()[:16]
check_eq(svc.log[0][2], want, "the log keeps the first 16 hex digits of the SHA-256 of the image as uint8")
svc2 = S.Service(Fixed(), mode="topk", k=2)
check_eq([c for c, _ in svc2.query("c", x, 0.0)], [3, 0], "top-2 answers through the service")
report("test_service")
