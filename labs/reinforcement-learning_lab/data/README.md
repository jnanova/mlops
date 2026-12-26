# data/: the data of the lab

`foods.csv` (4,799 rows): the packaged foods sold in India of Release 1 of the food data of the course Data Wrangling and Visualisation
(an Open Food Facts snapshot of 28 November 2026) that carry a Nutri-Score grade and the nutrients the grade depends
on. Columns: `code` (barcode), `product_name`, `food_group`, `energy_kcal`, `fat`, `saturated_fat`,
`carbohydrates`, `sugars`, `protein`, `salt`, `fibre` (grams per 100 g; fibre is 0 with `fibre_given` = 0 when
the label does not give it, as Open Food Facts does when it computes the grade) and `grade` (a to e). Lab 2 turns
it into a contextual bandit: the context is a product's nutrients, the five arms are the grades, and the reward is
1 when the arm chosen is the product's grade.

Licence: Open Database License 1.0 for the database, Database Contents License 1.0 for its contents (see
`LICENSE.txt`). Made by `tools/make_data.py` of the course sources. Every other environment of the lab is generated
by Gymnasium or by `common/envs.py`, and needs no file.

`SHA256SUMS` lists the checksum of every file; `make data` in `l01_bandits` checks them.
