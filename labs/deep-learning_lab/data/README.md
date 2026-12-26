# The data of the Deep Learning lab

Everything the labs read is in this folder; no lab downloads anything. `make data` in `l01_tensors` checks every
file against `SHA256SUMS`.

| File | What it is | Used in |
|:--|:--|:--|
| `train-images-idx3-ubyte.gz`, `train-labels-idx1-ubyte.gz` | Fashion-MNIST, 60,000 training images (28 x 28, grey) and their labels | Labs 3-9 |
| `t10k-images-idx3-ubyte.gz`, `t10k-labels-idx1-ubyte.gz` | Fashion-MNIST, the 10,000 test images and labels | the test set, once, in Lab 8 |
| `food.csv.gz` | packaged foods sold in India: 6,457 products with their name, food group, NOVA group, seven nutrients (g per 100 g) and list of ingredients | Lab 2 (the nutrients), Labs 10-15 (the lists) |

**Splits.** Fashion-MNIST: the first 50,000 training images train, the last 10,000 validate, and the 10,000 test
images are looked at once, at the end of Lab 8. The food data: the column `split` gives `train` (3,844 products),
`val` (1,338) and `test` (1,275). The test products are chosen by the barcode (the CRC-32 of the code, remainder 0
on division by 5): the same locked test set as in the machine learning courses before this one. The labs open it
once, at the end of Lab 14.

**The columns of food.csv.gz.** `code` (the barcode, as text), `product_name`, `food_group`, `nova_group` (1 to 4,
or empty), `fat`, `saturated_fat`, `carbohydrates`, `sugars`, `fibre`, `protein`, `salt` (grams per 100 g, empty
where the label does not say), `ingredients` (the list as the labs read it: lower case, printable ASCII, spaces
collapsed), `ingredients_raw` (the list as it was entered), `split`.

## Where the data come from, and their licences

**Fashion-MNIST.** H. Xiao, K. Rasul and R. Vollgraf, *Fashion-MNIST: a Novel Image Dataset for Benchmarking
Machine Learning Algorithms*, arXiv:1708.07747, 2017. Zalando Research, https://github.com/zalandoresearch/fashion-mnist.
The four files are the ones published there, unchanged. Licence: MIT (see `LICENSE_Fashion-MNIST.txt`).

**The food data.** Open Food Facts (https://world.openfoodfacts.org), the products sold in India, a frozen
snapshot of 28 November 2026, cleaned into the course data set (Release 1) and cut down here to the columns above.
The database is available under the Open Database License (ODbL 1.0) and its contents under the Database Contents
License (DbCL 1.0); see `LICENSE_Open-Food-Facts.txt`. Open Food Facts is a collaborative project: the entries are
made by volunteers and may contain errors, which the labs meet now and then.
