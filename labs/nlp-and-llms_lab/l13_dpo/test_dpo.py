"""Tests of dpo.py (Lab 13). Run: make test (or python3 test_dpo.py)."""
import copy
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402
from transformers import AutoTokenizer, LlamaConfig, LlamaForCausalLM  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import dpo as D  # noqa: E402
import nlp  # noqa: E402
import sft_given  # noqa: E402

tok = AutoTokenizer.from_pretrained(nlp.model_path("foodgpt-tok"))
cfg = LlamaConfig(vocab_size=8000, hidden_size=32, intermediate_size=64, num_hidden_layers=2, num_attention_heads=2,
                  num_key_value_heads=1, max_position_embeddings=256, tie_word_embeddings=True, eos_token_id=0,
                  pad_token_id=0, bos_token_id=None)
torch.manual_seed(0)
m = LlamaForCausalLM(cfg).eval()

# 13.1
p, a = "Question: Who makes Maggi?", "Nestle"
got = D.seq_logprob(m, tok, [p, "Question: x?"], [a, "I do not know."])
ids, lab = sft_given.sft_example(tok, p, a)
with torch.no_grad():
    lp = torch.log_softmax(m(input_ids=torch.tensor([ids])).logits[0], -1)
want = sum(lp[t - 1, ids[t]].item() for t in range(len(ids)) if lab[t] != -100)
check(got.shape == (2,) and abs(got[0].item() - want) < 1e-4, "the sum over the answer's tokens, <|im_end|> included")
alone = D.seq_logprob(m, tok, ["Question: x?"], ["I do not know."])
check(abs(alone[0].item() - got[1].item()) < 1e-4, "padding in a batch changes nothing")

# 13.2
pc, pr, rc, rr = torch.tensor([-5.0, -3.0]), torch.tensor([-6.0, -2.0]), torch.tensor([-5.0, -3.0]), torch.tensor(
    [-5.0, -3.0])
loss, marg = D.dpo_loss(pc, pr, rc, rr, beta=0.5)
check(torch.allclose(marg, torch.tensor([0.5, -0.5])), "margins: beta times the gain on chosen minus on rejected")
check(abs(loss.item() - (-F.logsigmoid(torch.tensor([0.5, -0.5]))).mean().item()) < 1e-6, "the loss")
check(abs(D.dpo_loss(pc, pr, pc, pr)[0].item() - math.log(2)) < 1e-6, "policy = reference: log 2")

# 13.3: prefer one answer over another
sft_given.add_lora(m, ("q_proj", "v_proj", "o_proj", "up_proj", "down_proj"), r=8, alpha=16)
ref = copy.deepcopy(m)
for q in ref.parameters():
    q.requires_grad = False
pairs = [{"prompt": "Question: Who makes Maggi?", "chosen": "I do not know.", "rejected": "Amul"}] * 4
before = D.seq_logprob(m, tok, [pairs[0]["prompt"]] * 2, ["I do not know.", "Amul"]).detach()
h = D.train_dpo(m, ref, tok, pairs, steps=40, batch=4, beta=0.5, lr=5e-3, log=None)
after = D.seq_logprob(m, tok, [pairs[0]["prompt"]] * 2, ["I do not know.", "Amul"]).detach()
check(len(h) == 40 and h[-1][0] < h[0][0] and h[-1][2] == 1.0, "the loss falls; the pair is ranked right")
check((after[0] - after[1]) > (before[0] - before[1]) + 1, "the chosen answer gained on the rejected one")
check(not m.training and all(not q.requires_grad for q in ref.parameters()), "evaluation mode; the reference frozen")

# 13.4
check_eq(D.outcome("I do not know.", "0.5 g"), "abstained", "abstained")
check_eq(D.outcome("0.50 g", "0.5 g"), "right", "right")
check_eq(D.outcome("1.2 g", "0.5 g"), "wrong", "wrong")

report("test_dpo")
