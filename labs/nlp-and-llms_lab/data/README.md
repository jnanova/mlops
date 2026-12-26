# The data of Natural Language Processing and Large Language Models

Everything the labs read is in this folder; nothing is downloaded while you work. `sha256sum -c SHA256SUMS` checks
every file (Lab 1 does it for you). The licence texts are in `LICENSES/`. When you publish anything made from this
data, keep the attributions below.

## The running case: packaged foods sold in India

`food.csv.gz`: 6,753 packaged foods sold in India with an English name, from **Open Food Facts** (snapshot of 28
November 2026, the data set of Data Wrangling and Visualisation, Releases 1 and 2), one row per product: barcode (`code`), name, brand,
quantity, food group and subgroup, NOVA group, Nutri-Score grade, nine nutrients per 100 g (energy in kcal, fat,
saturated fat, carbohydrates, sugars, added sugars, fibre, protein, salt), additives, labels, the cleaned
ingredient list and the list as printed, and `split`.

- **Splits.** `train` 4,036, `val` 1,367, `test` 1,350, fixed by the CRC-32 of the barcode, as in the earlier
  courses. The `test` products are the locked test set: they are opened once, in Lab 15. The validation products
  are cut in two by the same checksum (even: `val_a`, used for the preference pairs of Lab 13; odd: `val_b`, used
  for evaluation).
- **Food groups.** 4,837 products have one of eleven groups; the classification labs use the nine that have enough
  products (`nlp.GROUPS`), leaving out *Baby foods and milks* (12) and *Alcoholic beverages* (3).
- **Licence.** Open Database Licence (ODbL 1.0); the individual contents under the Database Contents Licence (DbCL
  1.0). Attribution: © Open Food Facts contributors, https://world.openfoodfacts.org. A database derived from it
  must be shared under the ODbL.

`course/` holds what `tools/make_corpus.py` (seed 601) made from the products and the books, for the labs and the
course models:

| File | Records | What |
|:--|--:|:--|
| `pretrain_train.jsonl` | 22,236 | pretraining corpus: the sheet and three descriptions of each TRAIN product; the 18 books cut into passages |
| `pretrain_val.jsonl` | 1,649 | the same for the `val_b` products and the last 4% of each book |
| `sft_train.jsonl` | 16,028 | instruction data in the chat format (questions with one sheet or several, questions without a sheet, the food group, nutrition as JSON), TRAIN products |
| `sft_val.jsonl` | 2,775 | the same, `val_b` products |
| `qa_val.jsonl` | 6,779 | evaluation questions with their answers, with and without the sheet, `val_b` products |
| `qa_test.jsonl` | 13,154 | the same for the TEST products (Lab 15 only) |
| `prefs_train.jsonl` | 2,713 | preference pairs (prompt, chosen, rejected) for Lab 13 |
| `queries_train.jsonl`, `queries_val.jsonl`, `queries_test.jsonl` | 4,036; 698; 1,350 | known-item search queries with the codes of the products that answer them |

They are derived from the Open Food Facts data and share its licence.

## Text, treebanks and dictionaries

| Folder or file | What | Source | Licence |
|:--|:--|:--|:--|
| `gutenberg/` | 18 books of the NLTK selection of Project Gutenberg (Austen, Blake, Bryant, Burgess, Carroll, Chesterton, Edgeworth, the King James Bible, Melville, Milton, Shakespeare, Whitman) | NLTK data, `gutenberg` | public domain |
| `udhr/` | the Universal Declaration of Human Rights in English and ten languages of India (Bengali, Gujarati, Hindi, Kannada, Malayalam, Marathi, Punjabi, Sanskrit, Tamil, Urdu); Telugu is not in this collection | NLTK data, `udhr2` | the text of the United Nations (OHCHR), free to reproduce |
| `ud/` | Universal Dependencies 2.19: English EWT (train, dev, test), English PUD and Hindi PUD (1,000 parallel sentences each), Telugu MTG (train, dev, test) | universaldependencies.org | EWT and Telugu MTG: CC BY-SA 4.0; the two PUD treebanks: CC BY-SA 3.0 |
| `uner/` | Universal NER for the English Web Treebank (PER, LOC, ORG in BIO), train, dev, test | universalner.org | CC BY-SA 4.0 |
| `cmudict.txt.gz` | the CMU Pronouncing Dictionary 0.7a | Carnegie Mellon University, through NLTK | BSD-style; the notice is in `LICENSES/cmudict.txt` |
| `tokenizers/` | the tokeniser files of five public models: GPT-2, SmolLM2-135M, Qwen3-0.6B, multilingual BERT (cased) and MuRIL; each folder's `SOURCE.json` names the repository and the exact revision | Hugging Face | GPT-2: MIT; the others: Apache 2.0 (`LICENSES/Apache-2.0.txt`) |

The treebanks and Universal NER ask that published work cite them: Universal Dependencies (de Marneffe and others,
2021, *Computational Linguistics* 47(2)), the English Web Treebank (Silveira and others, 2014) and Universal NER
(Mayhew and others, 2024, NAACL).

## The course models

They are in `../models/`, with their own README.
