# Preregistration: food groups from product names

Written on 30 December 2026, before the locked part of `data/names.csv` was used for
anything. The file `experiments/confirm.py` was written on the same day and carries out
exactly this plan.

## 1. Question

A shop wants to guess the food group of a packaged food from its name. Do features built
from characters (n-grams of 2 to 5 characters) classify the names better than features
built from words (single words and pairs of words), and does the answer change when the
names contain typing errors?

## 2. What is already known

Experiments E1 to E6 used the open part only. Over 30 runs, the character model was
0.55 points better on clean names (95% interval from -0.83 to 1.93) and 10.8 points
better on names with typing errors (95% interval from 8.4 to 13.3).

## 3. Hypotheses

- **H1, primary.** On names with typing errors, the character model has a higher
  accuracy than the word model.
- **H2, secondary.** On clean names, the two models differ in accuracy.
- **H3, secondary.** On clean names that contain at least one word which does not occur
  in the training names, the two models differ in accuracy.

## 4. Data

- Training: all 3,044 different names of the open part.
- Test: all 759 different names of the locked part. No name is left out.
- Typing errors: `names.typos` with the rate 0.1 and the seed 702.

## 5. Models

`word12` and `char` of `rmlab/names.py`. For each, C is chosen from the grid
0.03, 0.1, 0.3, 1, 3, 10 on 20% of the open names (split with the seed 702); then the
model is trained once on all open names.

## 6. Analysis

- Measure: accuracy; the difference is character model minus word model.
- Interval: 95% percentile bootstrap over the test names, 10,000 draws, seed 702.
- Test: exact McNemar test, two-sided, for each hypothesis; Holm's correction over the
  three tests; level 0.05.
- H1 is supported if the difference is positive and the adjusted p-value is at most
  0.05.

## 7. Power

Simulated with the disagreement between the models seen on the open names. For H1 the
power is above 0.99. For H2 and H3 it is only about 0.05 and 0.10, because the expected
differences are small and 759 names are few. A result for H2 or H3 that is not
significant will therefore be reported as "not decided", never as "no difference".

## 8. What will be reported

All three results, whatever they are. Anything else that is looked at in the locked part
will be called exploratory. The locked part is used once.
