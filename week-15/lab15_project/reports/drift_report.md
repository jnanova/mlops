# Drift report: the batch of young customers (Lab 14)

Log lines checked: 500 (the second batch of Part D), model version 1, commit 9e5fd21.

1. **What changed (row 5):** warnings for AGE (PSI 5.4487), MARRIAGE (0.5063) and LIMIT_BAL (0.1230);
   all other inputs below 0.10. Domain classifier ROC AUC 0.820 (warning), mostly through AGE.
   No action threshold: LIMIT_BAL is an important input, but its PSI is below 0.25.
2. **The scores (row 6):** ok. PSI 0.0139; mean probability 0.230 (test customers 0.222);
   13.2% flagged (normal range 9% to 15%).
3. **Possible causes:** all customers of the batch are aged 21 to 29 (mean age about 26). Marriage and
   credit limit changed with the age. No request was refused. A real change of customers, not a data
   error; the data scientist asks the business whether a campaign for young customers started.
4. **Decision:** no retraining (T38: only warnings in row 5, row 6 ok). The model card (T37) gives, for
   customers aged 21 to 29, ROC AUC 0.786, recall 0.407, calibration gap +0.009: no warning in row 7.
   Watch row 7 for the age group 21 to 29 every month. Owner: the data scientist.
