# A tour of Markdown

Markdown is *plain text* with a few **marks**. A blank line
starts a new paragraph; a single line break does not.

## Lists and links

Steps for Session 20:

1. Write the file.
2. Convert it with `pandoc`.
3. Open the result in a browser.

- The rules: [CommonMark](https://commonmark.org)
- A leaf image: ![A rust leaf](rust_0030.png)

## Code and tables

```bash
cut -d, -f5 reviews.csv | tail -n +2 | sort | uniq -c
```

| Label    | Reviews |
|:---------|--------:|
| positive |    1326 |
| negative |     357 |
| neutral  |     317 |

> Look at the data before you train on it.

## Extras on GitHub

- [x] Session 19: tidy the lab record
- [ ] Session 20: write a data card

The sigmoid is $\sigma(z) = 1/(1 + e^{-z})$.
