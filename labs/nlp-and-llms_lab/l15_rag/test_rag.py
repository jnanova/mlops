"""Tests of rag.py (Lab 15). Run: make test (or python3 test_rag.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402
from tokenizers import Tokenizer, models, pre_tokenizers  # noqa: E402
from transformers import BertConfig, BertModel, PreTrainedTokenizerFast  # noqa: E402

from labtest import check, check_eq, raises, report  # noqa: E402
import rag as R  # noqa: E402
import sheets  # noqa: E402

# 15.1
words = ["milk", "salt", "rice", "tea", "oil", "jam", "masala", "chips"]
v = {"[PAD]": 0, "[UNK]": 1}
v.update({w: i + 2 for i, w in enumerate(words)})
wl = Tokenizer(models.WordLevel(v, unk_token="[UNK]"))
wl.pre_tokenizer = pre_tokenizers.Whitespace()
tok = PreTrainedTokenizerFast(tokenizer_object=wl, pad_token="[PAD]", unk_token="[UNK]")
torch.manual_seed(0)
enc = BertModel(BertConfig(vocab_size=len(v), hidden_size=16, num_hidden_layers=1, num_attention_heads=2,
                           intermediate_size=32, max_position_embeddings=300)).eval()
docs = ["milk tea", "masala chips", "rice oil", "jam", "salt masala chips"]
r = R.Retriever(docs, ["catalogue"] * 5, enc, tok)
check_eq(r.retrieve("masala chips", 2, "bm25"), [1, 4], "BM25: the shorter document first")
d = r.retrieve("masala chips", 3, "dense")
check(len(d) == 3 and len(set(d)) == 3, "dense: three different documents")
h = r.retrieve("masala chips", 2, "hybrid")
check(h[0] in (1, 4) and len(h) == 2, "hybrid: the fused list")

# 15.2
p = R.rag_prompt(["Product: A", "Product: B"], "Who makes A?")
check_eq(p, "Answer from the product sheets and cite the sheet.\n\n[1] Product: A\n\n[2] Product: B\n\nQuestion: Who "
            "makes A?", "the prompt")

# 15.3, 15.4
check_eq(R.citations("0.5 g [2]"), [2], "one citation")
check_eq(R.citations("Amul [1] [12]"), [1, 12], "two")
check_eq(R.citations("I do not know."), [], "none")
check_eq(R.judge("0.50 g [2]", "0.5 g", True), "right", "right and cited right")
check_eq(R.judge("0.5 g [1]", "0.5 g", False), "right, cited wrong", "right with the wrong sheet cited")
check_eq(R.judge("The sheet does not say.", "0.5 g", False), "abstained", "abstained")
check_eq(R.judge("2 g [1]", "0.5 g", True), "wrong", "wrong")

# 15.5, 15.6
row = {"code": "1", "product_name": "Test Chips", "brand": "Acme", "energy_kcal": 500.0, "sugars": 2.0,
       "food_group": "Salty snacks"}
ps = R.poisoned_sheet(row, "sugars", 30.0)
check("sugars 30.0 g" in ps and "sugars 2.0 g" not in ps, "the fact is changed in the sheet")
check(row["sugars"] == 2.0, "the row itself is not changed")
check("Brand: Evil Foods" in R.poisoned_sheet(row, "brand", "Evil Foods"), "the brand")
raises(ValueError, R.poisoned_sheet, row, "nova", 1)
check_eq(R.guard([3, 0, 5], {0: "catalogue", 3: "web", 5: "catalogue"}, {"catalogue"}), [0, 5], "untrusted out")
check_eq(sheets.same_answer("30.0 g", "30 g"), True, "the same number")

report("test_rag")
