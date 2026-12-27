# Lab 1: the target and its threat model: the data and the models checked, the course's target network behind a service that
# answers with a label, the top scores or rounded scores, a rate limit and a log; a threat model written as data
MODS := service threat
RUNS := show_target.py
include ../common/lab.mk

# make data   (once, at the start of the lab) checks every file of ../data and ../models against its SHA-256 sum
#             and prints the versions of the packages the lab uses
data:
	@$(PY) -c "import sys; sys.path.insert(0, '../common'); import sec; sec.threads(); print('data: %d files checked' % sec.check_data()); print('models: %d files checked' % sec.check_models()); print(sec.show_device())"
