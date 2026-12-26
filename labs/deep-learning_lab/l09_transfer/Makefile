# Lab 9: transfer learning: a network trained on five classes of Fashion-MNIST, moved to the other five with few
# labels
MODS := transfer
RUNS := show_transfer.py
MORE_CLEAN := *.pt
include ../common/lab.mk

# make pretrain   trains the source network on the five source classes (about a minute on a GPU, a few on a CPU)
#                 and keeps it in out/source_resnet.pt; make test and make run do it when it is missing
pretrain:
	@$(PY) -c "import transfer, dl; transfer.source_network(dl.device(), verbose=True)"
