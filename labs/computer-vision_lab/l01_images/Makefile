# Lab 1: images as arrays: decoding, shapes and types; grey from colour; sRGB and linear light; HSV; histograms and
# equalisation; Otsu's threshold; the channel statistics that normalise a network's input
MODS := images
RUNS := show_images.py
include ../common/lab.mk

# make data   (once, at the start of the lab) checks every file of ../data and ../models against its SHA-256 sum
#             and prints the device that PyTorch will use on this computer
data:
	@$(PY) -c "import sys; sys.path.insert(0, '../common'); import cv; print('data: %d files checked' % cv.check_data()); print('models: %d files checked' % cv.check_models()); print(cv.show_device())"
