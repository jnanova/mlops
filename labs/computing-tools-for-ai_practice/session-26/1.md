# Choosing a learning rate

Which learning rate (0.001, 0.01 or 0.1) gives the best validation accuracy for a small image
classifier? This project rebuilds the report `report/report.pdf` from nine training logs.

## How to rebuild

    make check    # check the raw data against SHA256SUMS and make them read-only
    make          # build results/, figures/ and report/report.pdf
    make clean    # delete everything that make built

Needs: bash, GNU make, Git, Python 3 with NumPy, matplotlib and nbconvert, and TeX Live with
latexmk. A full build takes about 5 seconds.

## Layout

| Path | What it is |
|:--|:--|
| `data/raw/` | the nine training logs (read-only; see `data/README.md`) |
| `SHA256SUMS` | checksums of the raw data |
| `src/` | shell scripts: summary, table, environment record |
| `notebooks/curves.ipynb` | draws `figures/curves.pdf`; run by make with nbconvert |
| `report/report.tex` | the report |
| `results/`, `figures/`, `build/` | made by `make`; not in Git |
