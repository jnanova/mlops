"""Tests of finetune.py (Lab 11). Run: make test (or python3 test_finetune.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
from tokenizers import Tokenizer, models, pre_tokenizers  # noqa: E402
from transformers import BertConfig, BertForMaskedLM, BertModel, PreTrainedTokenizerFast  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import finetune as F  # noqa: E402

# 11.1
g = torch.Generator().manual_seed(0)
ids = torch.randint(5, 100, (200, 50), generator=g)
special = torch.zeros(200, 50, dtype=torch.bool)
special[:, 0] = special[:, -1] = True
inp, lab = F.mask_tokens(ids, special, 4, 100, p=0.15, gen=torch.Generator().manual_seed(1))
chosen = lab != -100
check(abs(chosen.float().mean().item() * 50 / 48 - 0.15) < 0.01, "about 15% of the ordinary positions chosen")
check(not chosen[:, 0].any() and not chosen[:, -1].any(), "special positions never chosen")
check(torch.equal(lab[chosen], ids[chosen]), "labels hold the original ids")
masked = (inp == 4) & chosen
kept = (inp == ids) & chosen
check(abs(masked.sum().item() / chosen.sum().item() - 0.8) < 0.03, "80% of them masked")
check(0.08 < kept.sum().item() / chosen.sum().item() < 0.14, "about 10% kept (a random token may equal the old)")
check(torch.equal(inp[~chosen], ids[~chosen]), "the rest untouched")
a = F.mask_tokens(ids, special, 4, 100, gen=torch.Generator().manual_seed(1))
check(torch.equal(a[0], inp) and torch.equal(a[1], lab), "the same generator seed, the same masks")

# a tiny tokenizer and models
v = {"[PAD]": 0, "[UNK]": 1, "[CLS]": 2, "[SEP]": 3, "[MASK]": 4, "milk": 5, "sugar": 6, "salt": 7, "tea": 8,
     "chips": 9, "masala": 10}
wl = Tokenizer(models.WordLevel(v, unk_token="[UNK]"))
wl.pre_tokenizer = pre_tokenizers.Whitespace()
tok = PreTrainedTokenizerFast(tokenizer_object=wl, pad_token="[PAD]", unk_token="[UNK]", mask_token="[MASK]",
                              cls_token="[CLS]", sep_token="[SEP]")
cfg = BertConfig(vocab_size=len(v), hidden_size=16, num_hidden_layers=1, num_attention_heads=2, intermediate_size=32,
                 max_position_embeddings=32)

# 11.2
torch.manual_seed(0)
mlm = BertForMaskedLM(cfg).eval()
top = F.fill_mask(mlm, tok, "milk [MASK] tea", k=3)
with torch.no_grad():
    pr = torch.softmax(mlm(**tok("milk [MASK] tea", return_tensors="pt")).logits[0, 1], -1)
check(len(top) == 3 and abs(top[0][1] - pr.max().item()) < 1e-6 and top[0][1] >= top[1][1] >= top[2][1],
      "the most probable first, with its probability")

# 11.3 to 11.5
torch.manual_seed(0)
clf = F.Classifier(BertModel(cfg), 2)
enc = tok(["milk sugar tea", "salt"], padding=True, return_tensors="pt")
check_eq(tuple(clf(**enc).shape), (2, 2), "two scores per text")
texts = ["milk sugar", "sugar tea milk", "tea milk", "salt chips", "chips masala salt", "masala salt"] * 4
labels = [0, 0, 0, 1, 1, 1] * 4
losses = F.fine_tune(clf, tok, texts, labels, epochs=8, batch=8, lr=1e-3, head_lr=1e-2)
check(losses[-1] < 0.5 * losses[0] and not clf.training, "the loss falls; evaluation mode after")
check_eq(F.predict(clf, tok, ["sugar milk", "chips salt"]), [0, 1], "sweet and salty told apart")
frozen = F.Classifier(BertModel(cfg), 2)
w = frozen.encoder.embeddings.word_embeddings.weight.clone()
F.fine_tune(frozen, tok, texts, labels, epochs=1, batch=8, train_encoder=False)
check(torch.equal(w, frozen.encoder.embeddings.word_embeddings.weight), "a frozen encoder does not change")

# 11.6
enc_ = BertModel(cfg)
fresh = F.from_scratch(enc_, seed=3)
check(type(fresh) is BertModel and fresh.config.hidden_size == 16, "the same architecture")
check(not torch.equal(fresh.embeddings.word_embeddings.weight, enc_.embeddings.word_embeddings.weight), "new weights")
check(torch.equal(F.from_scratch(enc_, 3).encoder.layer[0].attention.self.query.weight,
                  fresh.encoder.layer[0].attention.self.query.weight), "the same seed, the same weights")

report("test_finetune")
