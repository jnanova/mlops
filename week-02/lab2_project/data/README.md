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
