"""latent.py (Lab 8): latent generation (Rombach and colleagues, 2022) and three ways to edit an image with a flow
model: inpainting (in the manner of RePaint, Lugmayr and colleagues, 2022), SDEdit (Meng and colleagues, 2022) and
inversion by integrating the ODE from the image to the noise.

The course's autoencoder (models/fashion_autoencoder.safetensors) maps a 28 x 28 image to a latent of 4 x 7 x 7
numbers, scaled so that the latents of the training images have standard deviation 1.

    encode_all(ae, images, batch)       the latents (N, 4, 7, 7) of uint8 images
    latent_loss(net, z0, y, gen, p_drop)   the flow-matching loss on latents, with the class dropped (10) at random
    sample_latent(net, ae, y, steps, gen)  Euler in the latent space, then the decoder: images in [-1, 1]
    inpaint(net, x, keep, y, steps, gen)   fills the pixels where keep is 0, keeping those where it is 1
    sdedit(net, x, y, strength, steps, gen)   noises x to t = strength and runs the flow back to 0
    invert(net, x, y, steps)            the noise that the ODE maps to x (Euler from t = 0 to 1)
    generate_from(net, z, y, steps, w)  the image that the ODE makes from a given noise                    (given)
    latent_net(), train_latent(...)     the small U-Net for latents and its training loop                   (given)
"""
import torch
import torch.nn.functional as F

NONE = 10


def _t(n, t):
    return torch.full((n,), float(t))


def encode_all(ae, images, batch=1000):
    """images: uint8 (N, 28, 28). Returns ae.encode of the images in [-1, 1], batch by batch, without gradients."""
    # TODO 8.1: Encoding a data set
    raise NotImplementedError("TODO 8.1")


def latent_loss(net, z0, y, gen=None, p_drop=0.1):
    """Flow matching on latents: eps ~ N(0, I), t ~ U(0, 1) per example, z_t = (1 - t) z0 + t eps, the class replaced
    by 10 with probability p_drop; the mean squared error of net(z_t, t, y) against eps - z0. Draw, in this order,
    eps, t and the drop mask from gen."""
    # TODO 8.2: The loss in the latent space
    raise NotImplementedError("TODO 8.2")


def sample_latent(net, ae, y, steps=16, gen=None, w=1.0):
    """Latent noise (B, 4, 7, 7) from gen; Euler from t = 1 to 0 with the guided velocity
    v_none + w (v_y - v_none) (one call on the doubled batch); then decode. Returns images in [-1, 1]."""
    # TODO 8.3: Sampling latents
    raise NotImplementedError("TODO 8.3")


def inpaint(net, x, keep, y, steps=32, gen=None):
    """x: images in [-1, 1] (B, 1, 28, 28); keep: (1 or B, 1, 28, 28) of 0/1. Start from noise; at each step, first
    overwrite the kept pixels with the known image noised to the current time, x_t = (1 - t) x + t eps (fresh eps
    from gen), then take the Euler step with the class y. At the end paste the known pixels back."""
    # TODO 8.4: Inpainting
    raise NotImplementedError("TODO 8.4")


def sdedit(net, x, y, strength, steps=32, gen=None):
    """Noise the image to t = strength (x_t = (1 - t) x + t eps, eps from gen) and run Euler from that t to 0 with
    the class y, with round(steps * strength) steps (at least 1)."""
    # TODO 8.5: SDEdit
    raise NotImplementedError("TODO 8.5")


def invert(net, x, y, steps=32):
    """The ODE run backwards: from the image at t = 0 to t = 1 by Euler steps z <- z + (t_next - t) v(z, t, y) on a
    uniform grid going up. Returns the noise."""
    # TODO 8.6: Inversion
    raise NotImplementedError("TODO 8.6")


def generate_from(net, z, y, steps=32, w=1.0):
    with torch.no_grad():
        B = z.shape[0]
        ts = torch.linspace(1, 0, steps + 1)
        for t, tn in zip(ts[:-1], ts[1:]):
            if w == 1.0:
                v = net(z, _t(B, t), y)
            else:
                vv = net(torch.cat([z, z]), _t(2 * B, t), torch.cat([y, torch.full_like(y, NONE)]))
                v = vv[B:] + w * (vv[:B] - vv[B:])
            z = z + (tn - t) * v
        return z


def latent_net():
    """A U-Net that stays at 7 x 7: 4 channels in and out, 64 channels inside, class-conditional (10 = no class)."""
    import gen
    return gen.UNet(cin=4, ch=(64,), classes=10, edim=128, nb=2)


def train_latent(net, z, y, steps, batch=128, lr=2e-3, gen=None, log_every=100):
    """AdamW with 100 warm-up steps and a cosine decay to 5%; batches drawn from gen. Returns the logged losses."""
    import math
    opt = torch.optim.AdamW(net.parameters(), lr=lr, weight_decay=0.0)
    sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: min(1.0, (s + 1) / 100) * (
        0.05 + 0.95 * 0.5 * (1 + math.cos(math.pi * min(s, steps) / steps))))
    log, run = [], 0.0
    net.train()
    for s in range(steps):
        idx = torch.randint(0, len(z), (batch,), generator=gen)
        loss = latent_loss(net, z[idx], y[idx], gen)
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0)
        opt.step()
        sched.step()
        run += loss.item()
        if (s + 1) % log_every == 0:
            log.append((s + 1, run / log_every))
            run = 0.0
    net.eval()
    return log
