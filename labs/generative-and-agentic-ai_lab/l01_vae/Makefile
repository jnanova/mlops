# Lab 1: the variational autoencoder: the KL term and the reparameterisation by hand, the negative ELBO, an MLP VAE
# on Fashion-MNIST, a two-dimensional latent space, interpolation, and the importance-weighted log-likelihood
MODS := vae
RUNS := show_vae.py
include ../common/lab.mk

# make data   (once, at the start of the lab) checks every file of ../data and ../models against its SHA-256 sum
#             and prints the versions of the packages the lab uses
data:
	@$(PY) -c "import sys; sys.path.insert(0, '../common'); import gen; gen.threads(); print('data: %d files checked' % gen.check_data()); print('models: %d files checked' % gen.check_models()); print(gen.show_device())"
