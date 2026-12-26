Advanced Machine Learning: the reference copy of the data set
================================================================

This folder holds the data set of the laboratory of the course: the packaged foods sold in India, from the open
database Open Food Facts, as it was made in a data-wrangling course (Data Wrangling and Visualisation) and used
in the first course in machine learning (Machine Learning). If you have it in your lab folder of that course
(machine-learning_lab), use your own. If you do not, or your copy does not pass its check, use this one: it is the same
data, made by the reference programs of the data-wrangling course.

WHAT IS INSIDE
  release/products_r1.parquet      Release 1: 10,600 products, one row each, 34 columns (barcode, name, brand,
                                   food group, NOVA group, Nutri-Score grade, energy and nutrients per 100 g,
                                   ingredient text, flags of data quality)
  release/DATA_DICTIONARY_r1.md    the columns of Release 1, with their types and how many products have each
  release/ingredients_r2.parquet   Release 2: the ingredients of the products (48,013 rows: code, rank,
                                   ingredient, percent)
  release/additives_r2.parquet     Release 2: the additives (17,002 rows: code, tag, E number, name, class)
  release/labels_r2.parquet        Release 2: the labels, such as "vegetarian" (8,927 rows: code, label)
  data/LICENSE.txt                 the licence of the data (below)
  data/PROVENANCE.txt              how and when the snapshot of Open Food Facts was taken; the raw files that it
                                   lists are in the lab pack of the data-wrangling course, not here

Both releases are CLEAN, NOT PREPROCESSED: every value has its right type and unit, and every rule of data
quality has been applied, but no missing value is filled in, nothing is scaled, no category is turned into
numbers and the products are not split into training and test sets. Those steps belong to a model, and the
labs do them inside their programs, on the training part only.

HOW TO USE IT
Unpack this file next to the folder advanced-machine-learning_lab (for example in your home folder), then fetch the data set into
the lab pack and check it, in the folder of Lab 1:

    tar xzf advanced-machine-learning_reference_release.tar.gz
    cd advanced-machine-learning_lab/l01_naive_bayes
    make fetch FROM=../../advanced-machine-learning_reference_release

The check ends with "RELEASE 1 OK" and "RELEASE 2 OK". Every later lab reads the data set from
advanced-machine-learning_lab/release.

THE DATA AND ITS LICENCE
The data come from Open Food Facts (https://world.openfoodfacts.org), a database of food products made by
volunteers. This copy is a frozen snapshot taken on 28 November 2026; the names of the contributors are not in
it. The database is made available under the Open Database License (ODbL) v1.0
(https://opendatacommons.org/licenses/odbl/1-0/), and its individual contents under the Database Contents
License (DbCL) v1.0 (https://opendatacommons.org/licenses/dbcl/1-0/). This copy is a database made from it, and
is shared under the ODbL too. You may use, share and adapt it, provided that you say that the data come from
Open Food Facts, share any database you make from it under the ODbL, and keep it open.
