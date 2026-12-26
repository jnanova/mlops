"""Tests of decoding.py (Lab 14). Run: make test (or python3 test_decoding.py)."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
from transformers import AutoTokenizer, LlamaConfig, LlamaForCausalLM  # noqa: E402
from transformers.generation.logits_process import (MinPLogitsWarper, RepetitionPenaltyLogitsProcessor,  # noqa: E402
                                                    TemperatureLogitsWarper, TopKLogitsWarper, TopPLogitsWarper)

from labtest import check, check_eq, report  # noqa: E402
import decoding as C  # noqa: E402
import nlp  # noqa: E402

torch.manual_seed(0)
S = torch.randn(4, 50) * 3
ids = torch.randint(0, 50, (4, 7))

# 14.1 to 14.5, against the library's processors
check(torch.allclose(C.temperature(S, 0.7), TemperatureLogitsWarper(0.7)(ids, S.clone())), "temperature")
check(torch.equal(C.top_k(S, 5), TopKLogitsWarper(5)(ids, S.clone())), "top-k")
for p in (0.5, 0.9, 0.99):
    check(torch.equal(C.top_p(S, p), TopPLogitsWarper(p)(ids, S.clone())), "top-p %.2f" % p)
for m in (0.05, 0.2):
    check(torch.equal(C.min_p(S, m), MinPLogitsWarper(m)(ids, S.clone())), "min-p %.2f" % m)
check(torch.allclose(C.repetition_penalty(S, ids, 1.3), RepetitionPenaltyLogitsProcessor(1.3)(ids, S.clone())),
      "repetition penalty")
check(torch.isfinite(C.top_p(torch.tensor([[10.0, 0.0, 0.0]]), 0.1)).sum() == 1, "one sure token: only it is kept")
check((C.top_k(S, 1) > float("-inf")).sum() == 4, "top-1 is greedy")

tok = AutoTokenizer.from_pretrained(nlp.model_path("foodgpt-tok"))
cfg = LlamaConfig(vocab_size=8000, hidden_size=32, intermediate_size=64, num_hidden_layers=2, num_attention_heads=2,
                  num_key_value_heads=1, max_position_embeddings=256, tie_word_embeddings=True, eos_token_id=0,
                  pad_token_id=0, bos_token_id=None)
torch.manual_seed(0)
m = LlamaForCausalLM(cfg).eval()

# 14.6
a = C.sample(m, tok, "Product: tea", 12, t=1.0, gen=torch.Generator().manual_seed(5))
b = C.sample(m, tok, "Product: tea", 12, t=1.0, gen=torch.Generator().manual_seed(5))
check(len(a) == 12 and a == b, "the same generator seed, the same text")
g = C.sample(m, tok, "Product: tea", 8, k=1, gen=torch.Generator().manual_seed(1))
p_ids = tok("Product: tea", add_special_tokens=False, return_tensors="pt")
ref = m.generate(**p_ids, max_new_tokens=8, do_sample=False, pad_token_id=0)[0, p_ids["input_ids"].shape[1]:]
check_eq(g, ref.tolist(), "top-k of 1 is greedy decoding")

# 14.7
lp = C.label_logprobs(m, tok, "Food group:", [" Beverages", " Salty snacks"])
pr = tok("Food group:", add_special_tokens=False)["input_ids"]
lab = tok(" Salty snacks", add_special_tokens=False)["input_ids"]
with torch.no_grad():
    L = torch.log_softmax(m(input_ids=torch.tensor([pr + lab])).logits[0], -1)
want = sum(L[len(pr) - 1 + i, t].item() for i, t in enumerate(lab))
check(lp.shape == (2,) and abs(lp[1].item() - want) < 1e-4, "the sum over the label's tokens")

# 14.8
check(abs(C.ece([0.9, 0.9, 0.9, 0.9], [1, 1, 1, 0]) - 0.15) < 1e-12, "confident at 0.9, right 3 times in 4")
check(abs(C.ece([0.25, 0.75], [0, 1], bins=2) - 0.25) < 1e-12, "two bins")
check(C.ece([1.0, 1.0], [1, 1]) == 0, "a confidence of 1 goes in the last bin")

# 14.9
t = C.Trie([[5, 6], [5, 7, 8], [9]])
check(set(t.children) == {5, 9} and t.children[5].children[6].end and not t.children[5].end, "the trie")
opts = [tok(" " + g_, add_special_tokens=False)["input_ids"] for g_ in nlp.GROUPS]
stop = tok.convert_tokens_to_ids("<|im_end|>")
got = C.constrained_greedy(m, tok, "Food group:", C.Trie(opts), stop)
check(got in opts, "an untrained model still gives one of the nine groups")

# 14.10
check_eq(C.few_shot([("Amul Butter", "Milk and dairy products")], "Lays Classic"),
         "Product: Amul Butter\nFood group: Milk and dairy products\n\nProduct: Lays Classic\nFood group:", "1 shot")
check_eq(C.few_shot([], "Tea"), "Product: Tea\nFood group:", "0 shots")
check(not math.isnan(lp.sum().item()), "no nan")

report("test_decoding")
