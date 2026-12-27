# The raw data

Nine training logs of a small image classifier: learning rates 0.001, 0.01 and 0.1, each with
seeds 1, 2 and 3, for 20 epochs. Each line holds a time, a level (INFO, WARN or ERROR) and
`key=value` fields; the line with `done` gives the best epoch and its validation accuracy.
`lr0.1_seed3.log` diverged at epoch 7 (`loss=nan`) and has no `done` line.

- Source: the course data pack `course-data`, folder `logs/runs`. The logs are simulated.
- Licence: free to use for teaching.
- Personal data: none.
- Checksums: `SHA256SUMS` in the top folder; check them with `make check`.
