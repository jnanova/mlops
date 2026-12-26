# Lab 1: text as the computer holds it: code points, UTF-8, aksharas, normal forms, tokens, sentences, Zipf and
# Heaps, edit distance and a spelling corrector
MODS := text
RUNS := show_text.py
include ../common/lab.mk

# make data   (once, at the start of the lab) checks every file of ../data and ../models against its SHA-256 sum
#             and prints the device that PyTorch will use on this computer
data:
	@$(PY) -c "import sys; sys.path.insert(0, '../common'); import nlp; print('data: %d files checked' % nlp.check_data()); print('models: %d files checked' % nlp.check_models()); print(nlp.show_device())"
