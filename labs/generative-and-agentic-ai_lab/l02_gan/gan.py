"""gan.py (Lab 2): generative adversarial networks (Goodfellow and colleagues, 2014) and the Wasserstein GAN with
a gradient penalty (Gulrajani and colleagues, 2017).

A generator G maps noise z ~ N(0, I) to a sample; a discriminator D maps a sample to a logit (the log-odds that it
is real). For the Wasserstein GAN the second network is a critic whose output is a score, not a logit.

    MLP(din, dout, hidden=128, depth=3)          a small network for points in the plane                   (given)
    d_loss(real_logits, fake_logits)             the discriminator's loss: -log D(x) - log(1 - D(G(z)))
    g_loss_saturating(fake_logits)               the generator's loss of the original minimax game: log(1 - D(G(z)))
    g_loss_nonsaturating(fake_logits)            the generator's loss used in practice: -log D(G(z))
    gradient_penalty(critic, real, fake, gen)    (|grad critic(x_hat)| - 1)^2 at points between real and fake
    train_gan(G, D, real, z_dim, steps, kind, ...)   alternating updates; returns the losses and snapshots
    mode_coverage(points, centres, radius)       (modes hit, share of points near a mode) for a ring of Gaussians
    DCGenerator(), DCDiscriminator()             the convolutional networks for 28 x 28 images             (given)
"""
import math

import numpy as np
import torch
from torch import nn
import torch.nn.functional as F


class MLP(nn.Module):
    def __init__(self, din, dout, hidden=128, depth=3):
        super().__init__()
        layers, d = [], din
        for _ in range(depth - 1):
            layers += [nn.Linear(d, hidden), nn.LeakyReLU(0.2)]
            d = hidden
        layers.append(nn.Linear(d, dout))
        self.net = nn.Sequential(*layers)

    def forward(self, x):
        return self.net(x)


def d_loss(real_logits, fake_logits):
    """Binary cross-entropy with the real samples labelled 1 and the generated ones 0, each averaged over its batch,
    then added: mean softplus(-real) + mean softplus(fake)."""
    # TODO 2.1: The discriminator's loss
    raise NotImplementedError("TODO 2.1")


def g_loss_saturating(fake_logits):
    """The generator of the minimax game minimises mean log(1 - D(G(z))) = mean -softplus(fake)."""
    # TODO 2.2: The saturating generator loss
    raise NotImplementedError("TODO 2.2")


def g_loss_nonsaturating(fake_logits):
    """The non-saturating generator loss: mean -log D(G(z)) = mean softplus(-fake)."""
    # TODO 2.3: The non-saturating generator loss
    raise NotImplementedError("TODO 2.3")


def gradient_penalty(critic, real, fake, gen=None):
    """x_hat = u real + (1 - u) fake with u ~ U(0, 1) drawn per row (from gen); the penalty is the mean over the
    batch of (||grad_x critic(x_hat)||_2 - 1)^2, built so that it can itself be differentiated (create_graph)."""
    # TODO 2.4: The gradient penalty
    raise NotImplementedError("TODO 2.4")


def train_gan(G, D, real, z_dim, steps, kind="nonsat", batch=256, lr=2e-4, n_critic=1, gp=10.0, gen=None,
              snap_every=None):
    """real: a tensor of real samples, drawn from at random each step. kind: "saturating", "nonsat" or "wgan-gp".
    Each step: n_critic updates of D (for "wgan-gp" the critic's loss is mean D(fake) - mean D(real) + gp * penalty),
    then one update of G with the loss of its kind (for "wgan-gp": -mean D(fake)). Adam with betas (0.5, 0.999),
    or (0.0, 0.9) for "wgan-gp". All randomness from gen. Returns (history, snapshots): history a list of (d loss,
    g loss) per step; snapshots a dict step -> 2,000 samples of G (a NumPy array) every snap_every steps."""
    # TODO 2.5: The training loop
    raise NotImplementedError("TODO 2.5")


def mode_coverage(points, centres, radius):
    """points (N, 2), centres (M, 2). A point is near a mode if it lies within radius of its nearest centre; a mode
    is hit if at least 1% of the points are near it. Returns (modes hit, share of points near some mode)."""
    # TODO 2.6: Counting the modes
    raise NotImplementedError("TODO 2.6")


class DCGenerator(nn.Module):
    """z (64) -> 128 x 7 x 7 -> 64 x 14 x 14 -> 1 x 28 x 28 in [-1, 1] (Radford and colleagues' DCGAN, made small)."""

    def __init__(self, z_dim=64):
        super().__init__()
        self.fc = nn.Sequential(nn.Linear(z_dim, 128 * 7 * 7), nn.BatchNorm1d(128 * 7 * 7), nn.ReLU())
        self.net = nn.Sequential(
            nn.ConvTranspose2d(128, 64, 4, 2, 1), nn.BatchNorm2d(64), nn.ReLU(),
            nn.ConvTranspose2d(64, 1, 4, 2, 1), nn.Tanh())

    def forward(self, z):
        return self.net(self.fc(z).view(-1, 128, 7, 7))


class DCDiscriminator(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(
            nn.Conv2d(1, 64, 4, 2, 1), nn.LeakyReLU(0.2),
            nn.Conv2d(64, 128, 4, 2, 1), nn.BatchNorm2d(128), nn.LeakyReLU(0.2),
            nn.Flatten(), nn.Linear(128 * 7 * 7, 1))

    def forward(self, x):
        return self.net(x).squeeze(1)


def ring(n, gen=None, k=8, r=2.0, sd=0.05):
    """n points from k Gaussians (standard deviation sd) on a circle of radius r; and the k centres."""
    centres = np.array([[r * math.cos(2 * math.pi * i / k), r * math.sin(2 * math.pi * i / k)] for i in range(k)])
    idx = torch.randint(k, (n,), generator=gen).numpy()
    pts = centres[idx] + sd * torch.randn(n, 2, generator=gen).numpy()
    return torch.tensor(pts, dtype=torch.float32), centres
