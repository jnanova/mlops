# products.csv

1,707 packaged foods and drinks sold in India, from Open Food Facts (snapshot of
28 November 2026; ODbL, see LICENSE_Open-Food-Facts.txt). One row per product.

| column | meaning |
|:--|:--|
| code | barcode (as text: keep the leading zeros) |
| name | name of the product, as entered |
| brand | first brand, as entered (may be empty) |
| kind | `food` (judged per 100 g), `drink` (per 100 ml), or empty: not given |
| group | food group of Open Food Facts (may be empty) |
| energy_kcal | energy, kcal per 100 g or 100 ml |
| fat, saturated_fat, sugars, salt | grams per 100 g or 100 ml |
| serving | one portion, in g (food) or ml (drink); empty if not given |

The kind was worked out from the pack size: a product sold by volume (ml) in the food
group Beverages, or a milk drink, is a drink; a product sold by weight (g) is a food;
oils, ghee, ice cream and sauces sold by volume are foods. 357 products are drinks,
1,100 foods and 250 do not give their kind: those are the ones whose kind the checker
must guess. The labels were entered by volunteers and contain mistakes: a few products
marked as drinks are creams, and some nutrients are wrong. Finding such mistakes is part
of the course.
