# data/: the data of the AI Security and Privacy lab

| File | What it is | Source and licence |
|:--|:--|:--|
| `train-images-idx3-ubyte.gz`, `train-labels-idx1-ubyte.gz` | Fashion-MNIST, the 60,000 training photos (28 x 28, grey) and their labels | Xiao, Rasul and Vollgraf (2017), Zalando Research; MIT licence (`LICENSE_Fashion-MNIST.txt`) |
| `t10k-images-idx3-ubyte.gz`, `t10k-labels-idx1-ubyte.gz` | Fashion-MNIST, the 10,000 test photos and their labels | the same |
| `food.csv.gz` | 6,753 packaged foods sold in India: name, brand, food group, Nutri-Score grade, the nutrients per 100 g, additives and ingredients, and a split (train, val, test) from a hash of the barcode | derived from Open Food Facts (snapshot of 28 November 2026), as in the course Data Wrangling and Visualisation; Open Database License 1.0 (`LICENSE_Open-Food-Facts.txt`) |

The files are those of the courses Deep Learning (Fashion-MNIST) and Natural Language Processing and Large Language
Models (the foods), unchanged. `common/sec.py` reads them:
`sec.fashion(split)` gives the photos ("train", "test", or "A" and "B", the two halves of the training photos: the
owner's data and the attacker's data of the labs), and `sec.food()` and `sec.grader_data()` give the foods.

`SHA256SUMS` lists the SHA-256 checksum of every file here except this README. `make data` in `l01_target` checks
them all; no lab downloads anything.
