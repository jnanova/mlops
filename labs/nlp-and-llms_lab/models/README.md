# The course models of Natural Language Processing and Large Language Models

Four small language models made for this course, with their two tokenisers. They are small on purpose: every lab
runs on a laptop's CPU in minutes. They are built with the same recipes as the large models of the lectures, at a
size that fits one. All were made on 7 December 2026 by `tools/make_models.py` (in the instructor's sources), on 4
CPU threads, with PyTorch 2.15.0 and transformers 5.27.0, from the files in `../data/course/`. The seeds are fixed.

Each model folder holds the Hugging Face format (`config.json`, `model.safetensors` in bfloat16, the tokeniser
files), `RECIPE.json` (its settings) and `train_log.jsonl` (its losses during training). They load with the Auto
classes of transformers, or with `nlp.load_gpt(name)` and `nlp.load_bert(name)` of `common/nlp.py`.

| Folder | What it is | Size | Made from | Used in |
|:--|:--|--:|:--|:--|
| `foodgpt-tok` | byte-level BPE tokeniser, 8,000 tokens, with `<\|endoftext\|>`, `<\|im_start\|>`, `<\|im_end\|>` and a ChatML chat template | | the pretraining corpus | Labs 10, 12 to 15 |
| `foodgpt-base` | decoder of the Llama family: 6 layers, width 256, 4 query heads sharing 2 key-value heads, SwiGLU (688), RMSNorm, rotary positions, tied embeddings | 6,401,280 parameters | 2,000 steps of 16 blocks of 512 tokens (16.4 million tokens; about 3.3 passes over the corpus), 74 minutes | Labs 10, 12, 14 |
| `foodgpt-chat` | `foodgpt-base` instruction-tuned, all weights, the loss on the answers only | 6,401,280 parameters | 16,028 conversations of `sft_train.jsonl`, 3 epochs (3,006 steps of 16), 23 minutes | Labs 12 to 15 |
| `foodbert-tok` | WordPiece tokeniser, 8,000 pieces, lower case | | the pretraining corpus | Labs 5, 6, 11 |
| `foodbert` | encoder of the BERT family: 4 layers, width 256, 4 heads, feed-forward 1,024; masked language modelling (15% of the pieces: 80% `[MASK]`, 10% random, 10% kept) | 5,347,904 parameters (5,273,600 in the encoder, 74,304 in the head that predicts masked pieces) | 2,500 steps of 32 blocks of 128 pieces, 24 minutes | Labs 5, 6, 11 |
| `foodbert-sim` | `foodbert` fine-tuned as a sentence encoder: mean pooling, InfoNCE with in-batch negatives (temperature 0.05) | 5,273,600 parameters (the encoder; pooling has none) | 800 steps of 64 (query, sheet) pairs of the TRAIN products, 13 minutes | Labs 5, 6, 15 |

**What they know.** The pretraining corpus (`pretrain_train.jsonl`, about 5 million tokens) holds the product
sheets and descriptions of the 4,036 TRAIN products and 18 public-domain books. No product of the validation or test
splits was seen in pretraining; the instruction data asks about TRAIN products only. A model this small writes
fluent sheets and short answers, and gets much wrong: the labs measure how much, and why.

**What they are not.** They are teaching models, not products. Do not use them to give anyone nutritional advice.

**Checking the files.** `sha256sum -c SHA256SUMS` in this folder (Lab 1 runs it with the data's checksums).

**Licence.** The models are made from the course data: the Open Food Facts database (Open Database Licence, ODbL
1.0; its contents under the Database Contents Licence, DbCL 1.0) and public-domain books of Project Gutenberg. The
model files are released for teaching under the same terms as the course data; when you share a model or its
outputs, say that it was trained on Open Food Facts data (© Open Food Facts contributors, ODbL).
