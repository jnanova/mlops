# The data of the study

## names.csv
4,764 packaged foods sold in India, from Open Food Facts (snapshot of 28 November 2026;
ODbL, see LICENSE_Open-Food-Facts.txt). One row per product.

| column | meaning |
|:--|:--|
| code | barcode (as text: keep the leading zeros) |
| name | name of the product, as entered |
| group | food group, one of seven |
| key | the name in lower case without punctuation; products with the same key have the same name |
| part | `open` or `locked` |

There are 3,803 different keys, 3,044 open and 759 locked. The locked part was chosen by a
rule that looks only at the key (a fifth of the values of a hash function), and it was
used once, for the test in `experiments/confirm.py`. The names and groups were entered by
volunteers; 48 keys occur with more than one group.

## search/
The literature search of Lectures 3 and 4, run on 30 December 2026 in OpenAlex over titles
and abstracts, years 2000 to 2026.

- `queries.csv`: the seven queries and their numbers of hits.
- `records.csv`: 171 records; the columns `characters` and `short` say whether the
  keyword rule of `rmlab/litsearch.py` found such words in the title or abstract.
- `decisions.csv`: the decisions about the 164 different works. `screener_a` was decided from
  title and abstract while the notes were prepared; `second_stage` from the abstract, read
  for a direct comparison of characters with words; `better` is what the abstract reports.
- `links.csv`, `works.csv`: citations to and from the 12 included works.

## refs/records.csv
Saved OpenAlex records of the works cited in the sample paper, for `rmlab/refs.py`.

## ratings.csv
INVENTED ratings for Lecture 12, made by `experiments/make_ratings.py`: 40 questions, two
systems, 5 raters, scores from 1 to 5.
