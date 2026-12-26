"""vae.py (Lab 1): the variational autoencoder of Kingma and Welling (2014) for binarised Fashion-MNIST.

An image x (784 pixels, each 0 or 1) is explained by a latent vector z (d numbers) with the prior p(z) = N(0, I) and
the decoder p(x | z), 784 independent Bernoulli pixels whose logits the decoder network outputs. The encoder gives
q(z | x) = N(mu, diag(exp(logvar))). Training maximises the evidence lower bound (ELBO)
    log p(x) >= E_q[log p(x | z)] - KL(q(z | x) || p(z)).

    binarise(images)                 uint8 images (N, 28, 28) -> float tensor (N, 784) of 0s and 1s      (given)
    kl_normal(mu, logvar)            KL(N(mu, diag(exp(logvar))) || N(0, I)) for each row
    reparameterise(mu, logvar, eps)  z = mu + sigma * eps, a sample of q(z | x) that gradients can pass through
    neg_elbo(x, logits, mu, logvar, beta=1.0)   (mean loss, mean reconstruction term, mean KL) of a batch
    VAE(d, hidden=400)               the networks; forward(x, eps) -> (logits, mu, logvar)
    train_vae(model, X, epochs, ...) minimises the negative ELBO with Adam; returns the per-epoch averages
    log_px_iw(model, x, k, gen)      the importance-weighted estimate of log p(x) with k samples (nats)
    interpolate(model, xa, xb, n)    the decoded images along the straight line between two latent means
"""
import math

import numpy as np
import torch
from torch import nn
import torch.nn.functional as F


def binarise(images):
    """Pixels of 128 or more become 1, the rest 0: each pixel is then a Bernoulli variable and -log p(x | z) is
    an exact negative log-likelihood in nats."""
    return torch.from_numpy((np.asarray(images).reshape(len(images), -1) >= 128).astype(np.float32))


def kl_normal(mu, logvar):
    """mu, logvar: (B, d). Returns (B,): sum over the d dimensions of
    KL(N(mu, s^2) || N(0, 1)) = 0.5 (mu^2 + s^2 - 1 - log s^2), with log s^2 = logvar."""
    # TODO 1.1: The KL term of two Gaussians
    raise NotImplementedError("TODO 1.1")


def reparameterise(mu, logvar, eps):
    """z = mu + exp(logvar / 2) * eps, with eps ~ N(0, I) drawn by the caller: the randomness is outside the
    network, so the gradient flows to mu and logvar."""
    # TODO 1.2: The reparameterisation
    raise NotImplementedError("TODO 1.2")


def neg_elbo(x, logits, mu, logvar, beta=1.0):
    """x: (B, 784) of 0/1; logits: (B, 784) from the decoder. The reconstruction term is -log p(x | z), the sum over
    pixels of the binary cross-entropy with logits; the loss is rec + beta * KL. Returns the batch means of
    (loss, rec, kl) as three scalar tensors."""
    # TODO 1.3: The negative ELBO
    raise NotImplementedError("TODO 1.3")


class VAE(nn.Module):
    """Encoder 784 -> hidden -> (mu, logvar) of size d; decoder d -> hidden -> 784 logits; ReLU between."""

    def __init__(self, d=16, hidden=400):
        super().__init__()
        self.d = d
        self.enc = nn.Sequential(nn.Linear(784, hidden), nn.ReLU())
        self.mu = nn.Linear(hidden, d)
        self.logvar = nn.Linear(hidden, d)
        self.dec = nn.Sequential(nn.Linear(d, hidden), nn.ReLU(), nn.Linear(hidden, 784))

    def encode(self, x):
        h = self.enc(x)
        return self.mu(h), self.logvar(h)

    def decode(self, z):
        return self.dec(z)

    def forward(self, x, eps):
        """eps: (B, d) standard normal noise. Returns (logits, mu, logvar)."""
        # TODO 1.4: The forward pass
        raise NotImplementedError("TODO 1.4")


def train_vae(model, X, epochs=10, batch=128, lr=1e-3, beta=1.0, gen=None):
    """Adam on the negative ELBO over shuffled batches of X (N, 784); the noise eps and the order of the batches
    come from the torch.Generator gen. Returns a list with one dict per epoch: the averages of loss, rec and kl."""
    # TODO 1.5: The training loop
    raise NotImplementedError("TODO 1.5")


def log_px_iw(model, x, k=100, gen=None):
    """x: (B, 784). For each row, log p(x) ~ logsumexp_j [log p(x | z_j) + log p(z_j) - log q(z_j | x)] - log k,
    with z_1 ... z_k drawn from q(z | x). Returns (B,) in nats. With k = 1 its mean is the ELBO; as k grows it
    rises towards log p(x) (Burda, Grosse and Salakhutdinov, 2016)."""
    # TODO 1.6: The importance-weighted estimate
    raise NotImplementedError("TODO 1.6")


def interpolate(model, xa, xb, n=8):
    """xa, xb: (784,) images. Encode both, take the n points mu_a + s (mu_b - mu_a) for s = 0, 1/(n-1), ..., 1,
    decode each and return the pixel probabilities (n, 784) (the sigmoid of the logits)."""
    # TODO 1.7: Interpolation in the latent space
    raise NotImplementedError("TODO 1.7")
