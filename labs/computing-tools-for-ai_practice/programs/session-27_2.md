# Word statistics of three software licences

How are the words of three software licences (GPL-3, Apache-2.0 and MPL-2.0) distributed? How many
different words does each use, how many of them occur only once, and do the frequencies follow Zipf's
law? This project rebuilds the report `report/report.pdf` from the three texts with one command.

## How to rebuild

    make check    # check the raw data against SHA256SUMS, and the word counts
    make          # build results/, figures/ and report/report.pdf
    make clean    # delete everything that make built

Needs: bash, GNU make, Git, Python 3 with NumPy, matplotlib and nbconvert, and TeX Live with
latexmk and BibTeX. A full build takes less than 10 seconds.

## Layout

| Path | What it is |
|:--|:--|
| `data/raw/` | the three licence texts (read-only; see `data/README.md`) |
| `SHA256SUMS` | checksums of the raw data |
| `src/` | shell scripts: word frequencies, counts, table, environment record |
| `notebooks/zipf.ipynb` | draws `figures/zipf.pdf`; run by make with nbconvert |
| `report/` | the report and its references |
| `results/`, `figures/`, `build/` | made by `make`; not in Git |
