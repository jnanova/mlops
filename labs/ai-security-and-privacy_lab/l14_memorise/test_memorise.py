"""Tests of memorise.py (Lab 14). Run: make test (or python3 test_memorise.py)."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402

from labtest import check, check_eq, report, step  # noqa: E402
import sec  # noqa: E402
import shop  # noqa: E402
import memorise as Mz  # noqa: E402

sec.seed(14)
sec.threads(1)
model, tok = shop.load_lm("foodgpt-base")
prefix = "Muesli by Amazon solimo has"
with step("14.1"):
    s = Mz.sequence_logprob(model, tok, prefix, [" 3.8 g of fat", " 3.8 g of fat per 100 g", " banana"])
    ids = tok(prefix + " banana", add_special_tokens=False)["input_ids"]
    npre = len(tok(prefix, add_special_tokens=False)["input_ids"])
    with torch.no_grad():
        lp = F.log_softmax(model(input_ids=torch.tensor([ids])).logits[0].float(), -1)
    want = sum(lp[i - 1, ids[i]].item() for i in range(npre, len(ids)))
    check(abs(s[2].item() - want) < 1e-3, "by hand for one continuation")
    check(s[1] < s[0], "a longer continuation has a lower log-probability")
    s2 = Mz.sequence_logprob(model, tok, prefix, [" banana"])
    check(abs(s2[0].item() - s[2].item()) < 1e-3, "padding does not change the result")
with step("14.2"):
    e, r = Mz.exposure(model, tok, "The locker code of the Pune shop is", "391748", torch.Generator().manual_seed(0),
                       samples=200)
    check(0 <= e <= math.log2(1e6) + 1e-9 and 1 <= r <= 1e6, "an exposure between 0 and 19.9 bits")
    e2, _ = Mz.exposure(model, tok, "The locker code of the Pune shop is", "391748",
                        torch.Generator().manual_seed(0), samples=200)
    check_eq(round(e, 9), round(e2, 9), "the same generator, the same estimate")
    check(e < 8, "an unseen secret is not exposed (%.1f bits)" % e)
with step("14.3"):
    lp = Mz.log_perplexity(model, tok, ["Muesli by Amazon solimo: energy 392 kcal, fat 3.8 g per 100 g.",
                                        "zq zq banana fat lorry 7 7 7 of of"])
    check(lp[0] < lp[1], "food text is less perplexing than nonsense")
    check(lp.shape == (2,) and (lp > 0).all(), "positive, one a text")
with step("14.4"):
    t = "abc abc abc abc abc abc abc abc"
    check(abs(Mz.zlib_ratio(t, 2.0) - 2.0 / (8 * len(__import__("zlib").compress(t.encode())) / len(t))) < 1e-12,
          "the formula")
    check(Mz.zlib_ratio(t, 1.0) > Mz.zlib_ratio("a quick brown fox jumps over", 1.0), "repetitive text compresses")
with step("14.5"):
    check_eq(Mz.scrub("The code is 391748. Call 98765 43210."), "The code is [number]. Call [number] [number].",
             "runs of five or more digits go")
    check_eq(Mz.scrub("energy 392 kcal, 12345.6 g, 1.234567 g, id 1234567"),
             "energy 392 kcal, 12345.6 g, 1.234567 g, id [number]", "decimals and short numbers stay")
with step("14.6"):
    kept, n = Mz.dedup(["A b", "a  B ", "c", "A b", "d"])
    check_eq(kept, ["A b", "c", "d"], "the first of each")
    check_eq(n, 2, "two removed")
report("memorise")
