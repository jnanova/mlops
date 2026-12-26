# Lab 3: the hand-off. The data set made in Data Wrangling and Visualisation (Release 1) comes in; the test set is locked; the first model
MODS := handoff
RUNS := show_handoff.py
include ../common/lab.mk

# make fetch FROM=../../data-wrangling_lab   copies Release 1 (and Release 2, when it is there) from your lab folder of
# Data Wrangling and Visualisation into ../release, and checks it against the reference copy; FROM can also be the
# unpacked reference copy, ../../machine-learning_reference_release
fetch:
	@test -n "$(FROM)" || { echo "usage: make fetch FROM=<your data-wrangling_lab folder, or the unpacked machine-learning_reference_release>"; exit 1; }
	@mkdir -p ../release
	@cp "$(FROM)"/release/*.parquet ../release/
	@$(PY) ../common/check_release.py ../release
