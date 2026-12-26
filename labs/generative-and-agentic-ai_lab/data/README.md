# The data of the Generative and Agentic AI lab

Every file the labs read, checked by `make data` in `l01_vae` against `SHA256SUMS`.

| File | What it is | Used in |
|:--|:--|:--|
| `train-images-idx3-ubyte.gz`, `train-labels-idx1-ubyte.gz` | Fashion-MNIST, the 60,000 training images (28 x 28, grey) and their labels, in the original IDX format | Labs 1 to 8 |
| `t10k-images-idx3-ubyte.gz`, `t10k-labels-idx1-ubyte.gz` | Fashion-MNIST, the 10,000 test images and their labels | Labs 1 to 8 |
| `food.csv.gz` | 6,753 packaged foods sold in India, with name, brand, food group, nutrients per 100 g, Nutri-Score grade, NOVA group, ingredients and a split (train, val, test) by a hash of the barcode; the data of Data Wrangling and Visualisation and Natural Language Processing and Large Language Models | Labs 9 to 15 |
| `LICENSE_Fashion-MNIST.txt` | the licence of Fashion-MNIST (MIT) | |
| `LICENSE_Open-Food-Facts.txt` | the licence of the food data (Open Database Licence 1.0; contents under the Database Contents Licence 1.0) | |

**Fashion-MNIST** (Xiao, Rasul and Vollgraf, 2017; github.com/zalandoresearch/fashion-mnist) is © Zalando SE,
released under the MIT licence. The files are the originals, as in the Deep Learning pack.

**The food data** come from Open Food Facts (world.openfoodfacts.org), © Open Food Facts contributors, under the
Open Database Licence (ODbL 1.0). They were cleaned in Data Wrangling and Visualisation; the file is the same as in the Natural Language Processing and Large Language Models pack. When
you share anything made from them, say that it uses Open Food Facts data under the ODbL. The agent labs make a
shop's catalogue from them (`agent.catalogue()`): the 4,559 products with a name, a brand and the five nutrients the
shop's tools report, one per name and brand. The data are for teaching: do not use them, or anything a lab makes
from them, as nutritional advice.
