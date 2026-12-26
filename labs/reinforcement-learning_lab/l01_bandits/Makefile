# Lab 1: the multi-armed bandit: the 10-armed testbed, sample averages and constant step sizes, epsilon-greedy,
# optimistic starts, UCB1, Thompson sampling, the gradient bandit, regret
MODS := bandits
RUNS := show_bandits.py
include ../common/lab.mk

# make data   (once, at the start of the lab) checks every file of ../data and ../models against its SHA-256 sum
#             and prints the versions of the packages the lab uses
data:
	@$(PY) -c "import sys; sys.path.insert(0, '../common'); import rl; rl.threads(); print('data: %d files checked' % rl.check_data()); print('models: %d files checked' % rl.check_models()); print(rl.show_device())"
