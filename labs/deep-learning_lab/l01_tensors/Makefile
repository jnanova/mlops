# Lab 1: tensors, broadcasting and autograd; the network of Advanced Machine Learning rebuilt in PyTorch
MODS := tensors
RUNS := show_tensors.py
include ../common/lab.mk

# make data   (once, at the start of the lab) checks every file of ../data against its SHA-256 sum and prints the
#             device that PyTorch will use on this computer
data:
	@$(PY) -c "import sys; sys.path.insert(0, '../common'); import dl; n = dl.check_data(); print('data: %d files checked' % n); print(dl.show_device())" 
