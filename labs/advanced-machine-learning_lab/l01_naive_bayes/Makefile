# Lab 1: naive Bayes. The data set comes across from Machine Learning; NOVA group 4 from the nutrients and from the ingredients
MODS := nb
RUNS := show_nb.py
include ../common/lab.mk

# make fetch FROM=../../machine-learning_lab   copies Releases 1 and 2 from your lab folder of Machine Learning (its
# release/ folder) into ../release, and checks them against the reference copy; FROM can also be the unpacked
# reference copy, ../../advanced-machine-learning_reference_release
fetch:
	@test -n "$(FROM)" || { echo "usage: make fetch FROM=<your machine-learning_lab folder, or the unpacked advanced-machine-learning_reference_release>"; exit 1; }
	@mkdir -p ../release
	@cp "$(FROM)"/release/*.parquet ../release/
	@$(PY) ../common/check_release.py ../release
