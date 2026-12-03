# Data description

## Source

- Name: Default of Credit Card Clients
- Publisher: UCI Machine Learning Repository, dataset number 350
- Web page: https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients
- Original study: Yeh, I. C., and Lien, C. H. (2009). The comparisons of data
  mining techniques for the predictive accuracy of probability of default of
  credit card clients. Expert Systems with Applications, 36(2), 2473-2480.
- Licence: Creative Commons Attribution 4.0 International (CC BY 4.0)

## File

- File name: default of credit card clients.xls
- Stored in: data/raw/
- Downloaded on: (write the date)
- Downloaded by: (write your name)
- SHA-256 checksum: 30c6be3abd8dcfd3e6096c828bad8c2f011238620f5369220bd60cfc82700933

## Rules

- The data file is not stored in Git (see .gitignore).
- To rebuild the project, download the file from the web page above and
  check that its SHA-256 checksum matches the value above.

## Decisions about the data (Lab 2)

- All 30,000 rows are used, including the 35 rows that are duplicates when ID is ignored.
- The undocumented codes (EDUCATION 0, 5 and 6; MARRIAGE 0; -2 and 0 in the PAY_ columns)
  are kept unchanged. The models treat every column as a number.
- The column ID is not used as an input.
- The column SEX is used as an input in Lab 2 only, to compare model types.
  Whether it may be used is decided and recorded in Lab 3.
- Reason: Lab 2 compares model types on the same data. Changing the data is a separate
  decision, to be reviewed in Week 5 (feature engineering).

## Decisions about the inputs (Lab 3)

- SEX is not used as an input to the model (config.yaml: exclude_columns).
  Reasons: laws in many countries forbid credit decisions based on sex (T4), and
  the column gave almost no gain (logistic regression ROC AUC 0.708 with it,
  0.706 without it; T4).
- SEX stays in the data file, so that results can be checked separately for
  men and women (src/evaluate.py).
- AGE and MARRIAGE are still used as inputs. Some laws also restrict their use
  (T4). To be reviewed in Week 5 (fairness checks) and Week 9 (regulations).
- Decided by: the course instructor, acting as the bank's compliance officer.

## Review of the inputs (Week 9, T26)

- Reviewed against the rules on credit (T25, T26). The rules of the Reserve Bank of
  India say that lenders must not discriminate on grounds of sex, caste and religion.
  SEX stays excluded. The data has no column for caste or religion.
- AGE and MARRIAGE stay as inputs, for a bank in India. Without AGE, the model is less
  accurate for the oldest customers: the largest gap between the mean predicted
  probability and the actual default rate of an age group is 0.059 instead of 0.039
  (acceptance check 5 of T17 allows 0.05). Without MARRIAGE, the test ROC AUC is 0.778
  instead of 0.780. (T26 demonstration; the oldest group has only 76 test customers.)
- In other countries the answer can differ. In the United States, lenders must evaluate
  married and unmarried applicants by the same standards, and may use age in a credit
  score only if applicants aged 62 or more are not given a negative value for their
  age: a bank there would have to remove MARRIAGE and check the use of AGE.
- To be reviewed again when the laws change, or when the model is retrained.
- Decided by: the course instructor, acting as the bank's compliance officer.
