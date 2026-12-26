"""Tests of petsdata.py (Lab 4). Run: make test (or python3 test_petsdata.py)."""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import petsdata as P  # noqa: E402

# 4.4
img = torch.zeros(3, 10, 15, dtype=torch.uint8)
img[:, :, 2:12] = 100
img[:, :, 12:] = 200
x = P.eval_crop(img, 10)
check_eq(tuple(x.shape), (3, 10, 10), "the crop is size x size")
check(x.dtype == torch.float32, "float32")
check(torch.allclose(x, torch.full((3, 10, 10), 100 / 255)), "the centre square; the odd pixel left at the right")
x = P.eval_crop(img.transpose(1, 2).contiguous(), 5)
check(torch.allclose(x, torch.full((3, 5, 5), 100 / 255)), "a tall image: the odd pixel at the bottom; resized")
check(torch.equal(P.eval_crop(img, 7), P.eval_crop(img, 7)), "nothing random at test time")

# 4.5
ramp = (torch.arange(64) * 4).to(torch.uint8).repeat(3, 48, 1)       # brighter to the right
flips, outs = 0, []
for s in range(60):
    torch.manual_seed(s)
    outs.append(P.train_crop(ramp, 32))
    flips += int(outs[-1][:, :, :16].mean() > outs[-1][:, :, 16:].mean())
check(all(y.shape == (3, 32, 32) and y.dtype == torch.float32 and 0 <= y.min() and y.max() <= 1 for y in outs),
      "each crop is a float (3, 32, 32) in [0, 1]")
check(15 <= flips <= 45, "about half the crops are flipped (%d of 60)" % flips)
torch.manual_seed(5)
check(torch.equal(P.train_crop(ramp, 32), outs[5]), "the same seed, the same crop")
check(len({tuple(o[0, 0, [0, -1]].tolist()) for o in outs}) > 50, "crops differ from draw to draw")


# 4.6
class Slow:
    def __init__(self):
        self.taken = 0

    def __iter__(self):
        while True:
            time.sleep(0.02)
            self.taken += 1
            yield torch.zeros(8, 3, 4, 4), torch.zeros(8)


src = Slow()
ips, first = P.throughput(src, 5)
check_eq(src.taken, 6, "batches taken (one to start, then 5 timed)")
check(200 <= ips <= 420, "8 images every 0.02 s is about 400 images a second (got %.0f)" % ips)
check(first >= 0.015, "the first batch is timed on its own")

# given: the data set
tr, va = P.PetsDataset("train", 64), P.PetsDataset("val", 64)
check_eq((len(tr), len(va)), (2935, 745), "the training and validation images")
x, y = va[0]
check(x.shape == (3, 64, 64) and x.dtype == torch.float32 and 0 <= int(y) < 37, "an item: a normalised image and a breed")
check_eq(len(P.PetsDataset("train", 64, limit=5)), 185, "five images of each of the 37 breeds")
check_eq(P.species_of(torch.tensor([0, 1, 5, 11, 12])).tolist(), [0, 1, 0, 0, 1], "species of some breeds")

report("test_petsdata")
