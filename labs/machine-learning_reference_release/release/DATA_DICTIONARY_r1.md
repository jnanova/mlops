# Release 1: packaged foods sold in India (Open Food Facts)

Rows: 10600 products (one row each), sorted by code. Rejected: 596 products (see rejects_r1.csv).

CLEAN, NOT PREPROCESSED: values are as the labels give them, or missing. Nothing is imputed, scaled,
encoded or split. Missing means 'not given on the label or not entered'.

Data from Open Food Facts (https://world.openfoodfacts.org), Open Database License (ODbL) v1.0;
contents under the Database Contents License (DbCL) v1.0. See data/PROVENANCE.txt.

| column | type | given | description |
|:--|:--|--:|:--|
| code | str | 10600 | barcode (GTIN), as text; the key of every table of the release |
| product_name | str | 10025 | name of the product, as entered, in Unicode NFKC form |
| brand | str | 9485 | first brand listed, as written |
| brand_key | str | 9476 | brand for matching: lower case, a-z and 0-9 only |
| quantity_value | float64 | 4692 | pack size, in quantity_unit |
| quantity_unit | str | 4692 | g or ml |
| serving_value | float64 | 7534 | serving size, in serving_unit |
| serving_unit | str | 7534 | g or ml |
| food_group | category | 5076 | food group (Open Food Facts taxonomy, from food_groups_tags) |
| food_subgroup | category | 5063 | food subgroup (same taxonomy) |
| nova_group | Int8 | 5758 | NOVA group 1 to 4 (degree of processing) |
| nutriscore_grade | category | 5030 | Nutri-Score grade, ordered a < b < c < d < e |
| nutriscore_score | Int16 | 5030 | Nutri-Score points (lower is better) |
| energy_kcal | float64 | 10600 | energy, kcal per 100 g (or 100 ml); from kJ / 4.184 where only kJ was given |
| energy_source | str | 10600 | kcal or kJ: the unit in which energy was given |
| energy_mismatch | bool | 10600 | True if both kJ and kcal were given and disagree by more than 10% |
| fat | float64 | 10600 | g per 100 g |
| saturated_fat | float64 | 9031 | g per 100 g |
| trans_fat | float64 | 5202 | g per 100 g |
| carbohydrates | float64 | 10600 | g per 100 g |
| sugars | float64 | 9584 | g per 100 g (total sugars) |
| added_sugars | float64 | 7685 | g per 100 g |
| fibre | float64 | 5689 | g per 100 g (not required on Indian labels) |
| protein | float64 | 10600 | g per 100 g |
| salt | float64 | 9136 | g per 100 g (sodium x 2.5) |
| additives_n | Int16 | 6402 | number of additives found in the ingredients |
| ingredients_text | str | 6402 | list of ingredients, as entered |
| additives_tags | str | 3689 | additives, as tags (en:e330, ...) |
| labels_tags | str | 4153 | labels and marks, as tags (en:vegetarian, ...) |
| categories_tags | str | 6820 | categories, as tags |
| barcode_valid | bool | 10600 | True if the barcode's check digit is right |
| possible_duplicate | bool | 10600 | True if another product has the same name, brand and pack size |
| created | datetime64[s] | 10600 | when the product was added (UTC) |
| last_modified | datetime64[s] | 10600 | when it was last changed (UTC) |

## Nutrients

| nutrient | label | unit | required on Indian labels | given | median | max |
|:--|:--|:--|:--|--:|--:|--:|
| energy_kcal | Energy | kcal | yes | 10600 | 374.0 | 900.0 |
| fat | Total fat | g | yes | 10600 | 9.5 | 100.0 |
| saturated_fat | Saturated fat | g | yes | 9031 | 3.7 | 93.4 |
| trans_fat | Trans fat | g | yes | 5202 | 0.0 | 46.3 |
| carbohydrates | Carbohydrate | g | yes | 10600 | 44.0 | 100.0 |
| sugars | Total sugars | g | yes | 9584 | 6.0 | 100.0 |
| added_sugars | Added sugars | g | yes | 7685 | 1.1 | 100.0 |
| fibre | Dietary fibre | g | no | 5689 | 3.9 | 96.0 |
| protein | Protein | g | yes | 10600 | 7.0 | 95.7 |
| salt | Salt (sodium x 2.5) | g | as sodium | 9136 | 0.4 | 100.0 |
