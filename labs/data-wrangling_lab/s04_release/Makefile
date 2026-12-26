# Session 4: joins and reshaping; Release 1 of the data set
MODS := release
RUNS := show_release.py
include ../common/lab.mk

# make release: writes Release 1 into ../release and checks it against the reference copy
release:
	@$(PY) release.py ../release
	@$(PY) ../common/check_release.py ../release
