"""Tests of attention.py (Lab 13). Run: make test (or python3 test_attention.py)."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402

from labtest import check, report  # noqa: E402
import attention as A  # noqa: E402

torch.manual_seed(0)
# 13.1
q, k, v = torch.randn(2, 5, 8), torch.randn(2, 7, 8), torch.randn(2, 7, 3)
o, w = A.attention(q, k, v)
check(o.shape == (2, 5, 3) and w.shape == (2, 5, 7), "shapes: outputs Tq x dv, weights Tq x Tk")
check(torch.allclose(w.sum(-1), torch.ones(2, 5), atol=1e-6), "each row of weights sums to 1")
check(torch.allclose(o, F.scaled_dot_product_attention(q, k, v), atol=1e-5), "= F.scaled_dot_product_attention")
check(torch.allclose(w[0, 0], torch.softmax(q[0, 0] @ k[0].T / math.sqrt(8), 0), atol=1e-6), "scaled by sqrt(d)")
m = torch.rand(2, 5, 7) > 0.3
m[..., 0] = True
o2, w2 = A.attention(q, k, v, m)
check(bool((w2[~m] == 0).all()), "masked keys get weight 0")
check(torch.allclose(o2, F.scaled_dot_product_attention(q, k, v, attn_mask=m), atol=1e-5), "with a mask, too")

# 13.2, 13.3
pm = A.padding_mask(torch.tensor([3, 1, 4]), 5)
check(pm.dtype == torch.bool and pm.tolist()[1] == [True, False, False, False, False] and pm.sum().item() == 8,
      "the padding mask")
cm = A.causal_mask(4)
check(cm.tolist() == [[True, False, False, False], [True, True, False, False], [True, True, True, False],
                      [True, True, True, True]], "the causal mask")
x = torch.randn(1, 6, 4)
oc, _ = A.attention(x, x, x, A.causal_mask(6))
xf = x.clone()
xf[0, 4:] += 10.0
oc2, _ = A.attention(xf, xf, xf, A.causal_mask(6))
check(torch.allclose(oc[0, :4], oc2[0, :4], atol=1e-6), "causal: changing the future leaves the past alone")

# 13.4
d, h = 16, 4
mh = A.MultiHead(d, h)
ref = torch.nn.MultiheadAttention(d, h, batch_first=True)
with torch.no_grad():
    ref.in_proj_weight.copy_(mh.qkv.weight)
    ref.in_proj_bias.copy_(mh.qkv.bias)
    ref.out_proj.weight.copy_(mh.out.weight)
    ref.out_proj.bias.copy_(mh.out.bias)
x = torch.randn(3, 6, d)
lengths = torch.tensor([6, 4, 2])
keep = A.padding_mask(lengths, 6)
mine = mh(x, keep[:, None, None, :])
theirs, tw = ref(x, x, x, key_padding_mask=~keep, average_attn_weights=False)
check(mine.shape == (3, 6, d), "B x T x d out")
check(torch.allclose(mine, theirs, atol=1e-5), "= nn.MultiheadAttention with the same weights and padding mask")
check(mh.weights.shape == (3, h, 6, 6) and torch.allclose(mh.weights, tw, atol=1e-5), "the weights of every head")
mc = mh(x, A.causal_mask(6))
tc, _ = ref(x, x, x, attn_mask=~A.causal_mask(6))
check(torch.allclose(mc, tc, atol=1e-5), "and with the causal mask")

# 13.5
pool = A.AttentionPool(d)
pv, pw = pool(x, keep)
check(pv.shape == (3, d) and pw.shape == (3, 6), "pooled B x d, weights B x T")
check(bool((pw[1, 4:] == 0).all()) and torch.allclose(pw.sum(1), torch.ones(3), atol=1e-6), "padding gets nothing")
check(torch.allclose(pv[2], pw[2, :2] @ x[2, :2], atol=1e-6), "the pooled vector is the weighted sum")
check(isinstance(pool.q, torch.nn.Parameter) and pool.q.shape == (d,), "the query is learnt")

# 13.6
torch.manual_seed(0)
clf = A.AttnClassifier(50, 16, 4)
ids = torch.randint(2, 50, (3, 6))
ids[1, 4:] = 0
ids[2, 2:] = 0
z = clf(ids, lengths)
check(z.shape == (3,), "one logit per list")
ids2 = ids.clone()
ids2[2, 2:] = 7
check(torch.allclose(clf(ids2, lengths), z, atol=1e-6), "what lies in the padding changes nothing")
perm = torch.tensor([1, 0, 3, 2, 4, 5])
check(torch.allclose(clf(ids[:, perm], lengths)[0], z[0], atol=1e-5),
      "without positions, the order of the tokens does not matter (Lab 14 adds them)")

# 13.7
import text  # noqa: E402
vocab = text.Vocab.build([["sugar", "salt", "flavour"]])
items = [([2, 3, 4], 1.0), ([4, 2], 0.0), ([3], 1.0)]
torch.manual_seed(0)
clf = A.AttnClassifier(len(vocab), 8, 2)
with torch.no_grad():
    clf.emb.weight[vocab.stoi["flavour"]] = 5.0 * clf.pool.q / clf.pool.q.norm()
top = A.top_tokens(clf, vocab, items, "cpu", k=3)
check(sum(c for _, c in top) == 3 and all(t in vocab.itos for t, _ in top), "one top token for each list")
report("test_attention")
