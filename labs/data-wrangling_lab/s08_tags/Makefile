# Session 8: tags and taxonomies; Release 2 of the data set
MODS := tags
RUNS := show_tags.py
include ../common/lab.mk

# make release: writes Release 2 into ../release and checks Releases 1 and 2 against the reference copy
release:
	@$(PY) tags.py ../release
	@$(PY) ../common/check_release.py ../release
