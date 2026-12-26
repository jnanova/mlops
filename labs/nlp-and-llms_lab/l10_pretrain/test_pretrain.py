"""Tests of pretrain.py (Lab 10). Run: make test (or python3 test_pretrain.py)."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import torch  # noqa: E402
from transformers import LlamaConfig, LlamaForCausalLM  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import pretrain as P  # noqa: E402

# 10.1
texts = ["sugar, wheat flour, salt", "milk solids, sugar", "wheat flour, edible oil, salt"] * 20
tok = P.train_tokenizer(texts, V=300)
check(tok.get_vocab_size() <= 300 and tok.token_to_id("<|endoftext|>") == 0, "at most 300 entries; the special first")
e = tok.encode("wheat flour, sugar")
check(tok.decode(e.ids) == "wheat flour, sugar", "decode gives the text back")
check(len(e.ids) < len("wheat flour, sugar"), "frequent words become few tokens")

# 10.2
b = P.pack([[5, 6, 7], [8, 9], [10]], 4, 0)
check(torch.equal(b, torch.tensor([[5, 6, 7, 0], [8, 9, 0, 10]])), "joined with eos, cut in 4s, the rest dropped")
check_eq(P.pack([[1]], 4, 0).shape, (0, 4), "too short for one block")

# 10.3
for kw in (dict(tie_word_embeddings=True), dict(tie_word_embeddings=False), dict(num_key_value_heads=4)):
    c = LlamaConfig(vocab_size=500, hidden_size=64, intermediate_size=172, num_hidden_layers=3, num_attention_heads=4,
                    **dict(dict(num_key_value_heads=2), **kw))
    check_eq(P.llama_params(c), sum(p.numel() for p in LlamaForCausalLM(c).parameters()), "parameters of %s" % kw)

# 10.4
check_eq(P.train_flops(8e9, 15e12), 7.2e23, "an 8-billion model on 15 trillion tokens")

# 10.5
torch.manual_seed(0)
m = LlamaForCausalLM(P.tiny_gpt(32, 1, 20))
blocks = torch.tensor([[1, 2, 3, 4, 5, 6, 7, 8] * 4] * 8)
losses = P.train_lm(m, blocks, steps=40, batch=4, lr=1e-2)
check(len(losses) == 40 and losses[-1] < 0.3 * losses[0], "a repeated pattern is learnt")
check(not m.training, "left in evaluation mode")

# 10.6
N = np.array([1e4, 3e4, 1e5, 3e5, 1e6])
a, alpha, E = P.fit_power_law(N, 40 * N ** -0.35 + 2.1)
check(abs(a - 40) < 0.1 and abs(alpha - 0.35) < 1e-3 and abs(E - 2.1) < 1e-3, "the law is found again")

# 10.7
with torch.no_grad():
    want = math.exp(m(input_ids=blocks[:2], labels=blocks[:2]).loss.item())
check(abs(P.perplexity(m, blocks[:2]) - want) < 1e-6 * want, "one batch: exp of its loss")
uni = LlamaForCausalLM(P.tiny_gpt(32, 1, 20))
with torch.no_grad():
    for p_ in uni.parameters():
        p_.zero_()
check(abs(P.perplexity(uni, blocks) - 20) < 1e-3, "a model that knows nothing has perplexity V")

report("test_pretrain")
