"""Tests of sft.py (Lab 12). Run: make test (or python3 test_sft.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
from torch import nn  # noqa: E402
from transformers import AutoTokenizer, LlamaConfig, LlamaForCausalLM  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import nlp  # noqa: E402
import sft as T  # noqa: E402

# 12.1, 12.2
torch.manual_seed(0)
base = nn.Linear(6, 4)
lo = T.LoRALinear(base, r=2, alpha=8)
x = torch.randn(3, 6)
check(torch.allclose(lo(x), base(x)), "B = 0: at the start the adapter changes nothing")
check(not base.weight.requires_grad and lo.A.requires_grad and lo.B.requires_grad, "base frozen, A and B trained")
check(lo.A.shape == (2, 6) and lo.B.shape == (4, 2) and lo.scale == 4.0, "shapes and scale alpha / r")
with torch.no_grad():
    lo.B.normal_()
want = base(x) + 4.0 * x @ lo.A.T @ lo.B.T
check(torch.allclose(lo(x), want, atol=1e-6), "y = base(x) + scale x A^T B^T")
mg = T.merge(lo)
check(isinstance(mg, nn.Linear) and torch.allclose(mg(x), lo(x), atol=1e-5), "the merged layer gives the same")

# 12.3
cfg = LlamaConfig(vocab_size=8000, hidden_size=32, intermediate_size=64, num_hidden_layers=2, num_attention_heads=2,
                  num_key_value_heads=1, max_position_embeddings=256, tie_word_embeddings=True, eos_token_id=0,
                  pad_token_id=0, bos_token_id=None)
torch.manual_seed(0)
m = LlamaForCausalLM(cfg)
n = T.add_lora(m, ("q_proj", "v_proj"), r=4, alpha=8)
check_eq(n, 2 * (4 * 32 + 32 * 4) + 2 * (4 * 32 + 16 * 4), "trainable: A and B of q (32 out) and v (16 out) per layer")
check(isinstance(m.model.layers[1].self_attn.v_proj, T.LoRALinear) and isinstance(
    m.model.layers[1].self_attn.k_proj, nn.Linear), "only the named projections")

# 12.4, 12.5
tok = AutoTokenizer.from_pretrained(nlp.model_path("foodgpt-tok"))
msgs = [{"role": "user", "content": "How much salt?"}]
check_eq(T.chatml(msgs), tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True),
         "the same as the tokeniser's chat template")
two = msgs + [{"role": "assistant", "content": "0.5 g"}]
check_eq(T.chatml(two, gen=False), tok.apply_chat_template(two, tokenize=False), "a whole conversation")
ids, lab = T.sft_example(tok, "How much salt?", "0.5 g")
n_prompt = len(tok(T.chatml(msgs), add_special_tokens=False)["input_ids"])
check(lab[:n_prompt] == [-100] * n_prompt and lab[n_prompt:] == ids[n_prompt:], "the prompt is masked")
check_eq(tok.decode(ids[n_prompt:]), "0.5 g<|im_end|>", "the answer ends with <|im_end|>")
check(T.sft_example(tok, "x " * 600, "y") is None, "too long")

# 12.6
a, b, c = T.collate([([5, 6, 7], [-100, 6, 7]), ([8], [8])], 0)
check(a.tolist() == [[5, 6, 7], [8, 0, 0]] and b.tolist() == [[-100, 6, 7], [8, -100, -100]] and c.tolist() == [
    [1, 1, 1], [1, 0, 0]], "padded on the right")

# 12.7, 12.8
torch.manual_seed(0)
m2 = LlamaForCausalLM(cfg)
T.add_lora(m2, ("q_proj", "v_proj", "o_proj", "up_proj", "down_proj", "gate_proj"), r=8, alpha=16)
for p in m2.model.embed_tokens.parameters():
    p.requires_grad = True
ex = [T.sft_example(tok, "Which group is Amul Butter in?", "Milk and dairy products")]
losses = T.train_sft(m2, tok, ex * 4, steps=80, batch=4, lr=1e-2, log=None)
check(losses[-1] < 0.2 * losses[0] and not m2.training, "one answer learnt by heart; evaluation mode after")
got = T.generate(m2, tok, "Which group is Amul Butter in?", max_new=20)
check_eq(got, "Milk and dairy products", "greedy generation gives the answer back")
p_ids = tok(T.chatml([{"role": "user", "content": "Which group is Amul Butter in?"}]), return_tensors="pt")
ref = m2.generate(**p_ids, max_new_tokens=20, do_sample=False, eos_token_id=tok.convert_tokens_to_ids(T.IM_END),
                  pad_token_id=0)
check_eq(got, tok.decode(ref[0, p_ids["input_ids"].shape[1]:], skip_special_tokens=False).replace(
    T.IM_END, "").strip(), "the same as model.generate")

# 12.9
check_eq(T.exact_match(["0.5 g [1]", "12 kcal", "Sugary snacks"], ["0.50 g", "13 kcal", "sugary snacks."]), 2 / 3,
         "numbers compared as numbers; citations and full stops ignored")

report("test_sft")
