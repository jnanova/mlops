"""Tests of mark.py (Lab 9). Run: make test (or python3 test_mark.py)."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402

from labtest import check, report  # noqa: E402
import gen  # noqa: E402
import mark as M  # noqa: E402

gen.seed(9)
gen.threads(1)

# 9.6
g1 = M.green_list(17, 8000, 0.25, 7)
check(len(g1) == 2000 and len(set(g1.tolist())) == 2000, "a quarter of the vocabulary, no repeats")
check(torch.equal(g1, M.green_list(17, 8000, 0.25, 7)), "the same previous token gives the same list")
check(not torch.equal(g1, M.green_list(18, 8000, 0.25, 7)), "another previous token gives another list")
check(not torch.equal(g1, M.green_list(17, 8000, 0.25, 8)), "another key gives another list")
g = torch.Generator().manual_seed(7 * 1000003 + 17)
check(torch.equal(g1, torch.randperm(8000, generator=g)[:2000]), "drawn as the docstring says")

# 9.8
ids = [5]
for i in range(200):
    ids.append(int(M.green_list(ids[-1], 8000, 0.25, 3)[0]))
z, G, T = M.z_score(ids, 0.25, 3, 8000)
check(G == T == 200 and abs(z - (200 - 50) / math.sqrt(200 * 0.25 * 0.75)) < 1e-9, "all green: z = 17.3")
gg = torch.Generator().manual_seed(0)
rand = [int(v) for v in torch.randint(1, 8000, (2001,), generator=gg)]
z0, G0, T0 = M.z_score(rand, 0.25, 3, 8000)
check(T0 == 2000 and abs(z0) < 4, "random tokens: z near 0 (%.2f)" % z0)
z1, _, T1 = M.z_score(rand, 0.25, 3, 8000, start=1001)
check(T1 == 1000, "start: only tokens from start on are judged")


# 9.7 with a model whose scores are all equal
class Flat(torch.nn.Module):
    class config:
        vocab_size = 8000

    def forward(self, input_ids, cache=None, use_cache=True):
        class O:
            pass
        o = O()
        o.logits = torch.zeros(1, input_ids.shape[1], 8000)
        o.logits[..., 0] = -1e9                          # never the end
        o.cache = None
        return o


out = M.generate(Flat(), [11, 12], 300, torch.Generator().manual_seed(1), delta=0.0, key=3)
check(out[:2] == [11, 12] and len(out) == 302, "prompt kept, n new tokens")
zf, _, _ = M.z_score(out, 0.25, 3, 8000, start=2)
check(abs(zf) < 4, "no watermark: z small (%.2f)" % zf)
outm = M.generate(Flat(), [11, 12], 300, torch.Generator().manual_seed(1), delta=4.0, key=3)
zm, Gm, Tm = M.z_score(outm, 0.25, 3, 8000, start=2)
p = 0.25 * math.e ** 4 / (0.25 * math.e ** 4 + 0.75)
check(abs(Gm / Tm - p) < 0.06 and zm > 10, "delta 4 on flat scores: green share %.2f (expected %.2f)" % (Gm / Tm, p))
zw, _, _ = M.z_score(outm, 0.25, 4, 8000, start=2)
check(abs(zw) < 4, "the wrong key sees no watermark")

report("test_mark")
