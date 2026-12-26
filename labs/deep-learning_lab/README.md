# Deep Learning: the lab

Fifteen lab sessions of two hours, one folder each, in Python with PyTorch. Each lab builds a piece of deep learning
by hand first (a gradient, a layer, an optimiser, a convolution, a recurrent cell, attention, a transformer block)
and checks it against the PyTorch function that does the same job; then it trains networks on real data and looks
at what they learnt. The data are Fashion-MNIST (grey images of clothes and shoes) and the food data set of the
earlier courses (packaged foods sold in India), now read as text: the list of ingredients.

| Folder | Lab | What it does |
|:--|:-:|:--|
| `l01_tensors` | 1 | **the data come across** (`make data`); tensors, broadcasting, autograd against central differences; the network of Advanced Machine Learning rebuilt with autograd |
| `l02_food_mlp` | 2 | a Dataset and DataLoader for the food table; an `nn.Module` network for NOVA 4; the training loop with validation; saving and loading |
| `l03_fashion_mlp` | 3 | Fashion-MNIST with a multilayer perceptron: overfit one batch first; depth against width; the device and honest timing; the confusion matrix |
| `l04_init_norm` | 4 | signals through 20 layers for each initialisation; batch norm by hand against `nn.BatchNorm1d`; layer norm |
| `l05_regularise` | 5 | 2,000 training images: weight decay, dropout by hand, augmentation by hand, early stopping |
| `l06_optimisers` | 6 | SGD with momentum and AdamW written as optimisers and checked against PyTorch's; the learning-rate range test; warm-up and cosine; clipping; bf16; accumulation |
| `l07_convolution` | 7 | convolution with loops, then with im2col and one matrix product, against `F.conv2d`; pooling; receptive fields; costs |
| `l08_cnn` | 8 | LeNet and a small ResNet; the filters; saliency and Grad-CAM; **the Fashion-MNIST test set, once** |
| `l09_transfer` | 9 | transfer learning: a ResNet trained on five classes moved to the other five with 10 to 200 labels per class |
| `l10_tokens` | 10 | characters, words and byte-pair merges of the ingredient lists; a vocabulary; padding and masks; a bag of embeddings for NOVA 4 |
| `l11_rnn` | 11 | an RNN cell by hand against `nn.RNN`; gradients back through time; GRU and LSTM classifiers on packed sequences |
| `l12_char_lm` | 12 | a character language model of ingredient lists: counting models, a GRU, bits per character, sampling with temperature and top-k |
| `l13_attention` | 13 | attention by hand with padding and causal masks; multi-head attention against `nn.MultiheadAttention`; attention pooling |
| `l14_transformer` | 14 | positions; the pre-norm transformer block; an encoder for NOVA 4; parameters by formula; **the food test set, once** |
| `l15_gpt` | 15 | a small GPT over the characters of ingredient lists; a key-value cache that writes the same text faster |

`common/` holds what the labs share. `dl.py` gives the data, the device, seeds and honest timing, and `labtest.py`,
`labplot.py` and `figcheck.py` the small test library and the look of the figures. The rest is code that you write
yourself in one lab and that later labs are given, so that a missing step in Lab 5 does not stop Lab 9:
`train.py` (the training loop, Lab 2), `images.py` (Fashion-MNIST loaders and augmentation, Labs 3 and 5),
`optimsched.py` (warm-up and cosine, Lab 6), `nets.py` (the ResNet, Lab 8), `text.py` (tokens and vocabularies,
Lab 10), `textnets.py` (the text classifiers, Labs 10 and 11) and `attn.py` (attention, Lab 13).

## The data

Everything is in `data/`, with its sources and licences in `data/README.md`; no lab downloads anything. Run
`make data` in `l01_tensors` at the start of Lab 1: it checks every file and prints the device PyTorch will use.
Two test sets are locked: the Fashion-MNIST test images (opened once, at the end of Lab 8) and the test products of
the food data, the same as in the machine learning courses before this one (opened once, at the end of Lab 14).

## A GPU, or not

Every program runs on an NVIDIA GPU when PyTorch finds one, and on the CPU otherwise; `dl.device()` chooses, and
`DL_DEVICE=cpu make run` (or `DL_DEVICE=cuda`) overrides it. The sizes are chosen so that `make run` finishes in a
few minutes on a CPU. The times and results printed in the course notes were recorded on a computer **without a
GPU** (4 CPU threads, PyTorch 2.15): on a GPU the times are much shorter, and the last digits of a loss or an
accuracy can differ.

## Every lab folder

    make test     run the tests of the lab's program
    make run      run the lab's scripts (they print results and save figures in out/)
    make check    both
    make clean    remove out/ and Python's cache

Each program has steps marked `TODO`: read the step's description in the program, write it, and run `make test`
until its checks pass. The tests stop at the first step that is not written yet and name it; the others still run.

## Setting up

Python 3.11 or later, and the libraries of `requirements.txt`: PyTorch, NumPy, pandas and Matplotlib. On a
computer with a GPU, install the CUDA build of PyTorch that pytorch.org gives for its driver; without one, the CPU
build is enough. On a shared computer, `export OMP_NUM_THREADS=4` before a session keeps the machine responsive.
