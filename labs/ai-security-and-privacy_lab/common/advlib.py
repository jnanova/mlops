"""advlib.py: the course's reference attacks, the same functions as the solutions of Lab 2 (attacks.py), for the
labs that use an attack as a tool (Labs 3 to 6 and later). Write your own in Lab 2 first.

    fgsm(model, x, y, eps)                           one step of size eps along the sign of the gradient
    project(x_adv, x, eps, norm)                     the nearest point within the budget, then pixels in [0, 1]
    margin_loss(logits, y, target=None)              the margin loss of Carlini and Wagner (2017)
    pgd(model, x, y, eps, alpha, steps, ...)         projected gradient descent (Madry and colleagues, 2018)
    robust_accuracy(model, x, y, attack)             the share still classified correctly after the attack
    smallest_eps(model, x, y, attack, hi, iters)     the smallest successful budget of each image, by bisection
"""
import torch
import torch.nn.functional as F


def _b(v, x):
    """A budget or step size for every image: a number, or a tensor with one value per image, shaped to broadcast
    against the images x."""
    if torch.is_tensor(v):
        return v.view(-1, *([1] * (x.dim() - 1)))
    return v


def fgsm(model, x, y, eps):
    """x: (B, 1, 28, 28) in [0, 1]; y: (B,) true labels. x + eps * sign(grad of the cross-entropy), in [0, 1]."""
    x = x.clone().requires_grad_(True)
    loss = F.cross_entropy(model(x), y)
    g, = torch.autograd.grad(loss, x)
    return (x + _b(eps, x) * g.sign()).clamp(0, 1).detach()


def project(x_adv, x, eps, norm="linf"):
    """Move x_adv to the nearest point x + delta with ||delta|| <= eps ("linf": clip each pixel's change to
    [-eps, eps]; "l2": scale each image's change down to length eps if it is longer), then clip pixels to [0, 1].
    eps is a number or a tensor of one budget per image (use _b(eps, x) to shape it)."""
    delta = x_adv - x
    e = _b(eps, x)
    if norm == "linf":
        delta = torch.max(torch.min(delta, e), -e) if torch.is_tensor(e) else delta.clamp(-e, e)
    elif norm == "l2":
        n = delta.flatten(1).norm(dim=1).clamp_min(1e-12).view(-1, 1, 1, 1)
        delta = delta * (e / n).clamp(max=1.0)
    else:
        raise ValueError(norm)
    return (x + delta).clamp(0, 1)


def margin_loss(logits, y, target=None):
    """Untargeted: max over j != y of z_j, minus z_y (positive exactly when the image is misclassified). Targeted:
    z_t minus max over j != t of z_j (positive exactly when the target wins). One number per image."""
    cls = y if target is None else target
    z_c = logits.gather(1, cls.view(-1, 1)).squeeze(1)
    other = logits.masked_fill(F.one_hot(cls, logits.shape[1]).bool(), float("-inf")).max(1).values
    return other - z_c if target is None else z_c - other


def pgd(model, x, y, eps, alpha, steps, norm="linf", loss="ce", target=None, random_start=True, gen=None):
    """Projected gradient ascent on the attacker's loss: from x (or from a random point of the budget), repeat
    steps times: move by alpha along the steepest direction of the norm (the sign of the gradient for "linf"; the
    gradient divided by its L2 length for "l2"), then project. loss "ce": the cross-entropy of y (untargeted) or
    minus the cross-entropy of the target; "margin": margin_loss. Untargeted attacks keep, for each image, the first
    point found that is misclassified; targeted ones the first that is classified as the target. The random start is
    uniform in the L-infinity box, or a random direction of length eps times U(0, 1) for L2, drawn from gen."""
    e, a = _b(eps, x), _b(alpha, x)
    if random_start:
        if norm == "linf":
            d = (torch.rand(x.shape, generator=gen) * 2 - 1) * e
        else:
            d = torch.randn(x.shape, generator=gen)
            d = d / d.flatten(1).norm(dim=1).view(-1, 1, 1, 1) * e * torch.rand(x.shape[0], 1, 1, 1, generator=gen)
        xa = project(x + d, x, eps, norm)
    else:
        xa = x.clone()
    best = x.clone()
    done = torch.zeros(x.shape[0], dtype=torch.bool)
    for _ in range(steps):
        xa.requires_grad_(True)
        z = model(xa)
        if loss == "margin":
            obj = margin_loss(z, y, target).sum()
        elif target is None:
            obj = F.cross_entropy(z, y, reduction="sum")
        else:
            obj = -F.cross_entropy(z, target, reduction="sum")
        g, = torch.autograd.grad(obj, xa)
        with torch.no_grad():
            hit = z.argmax(1) != y if target is None else z.argmax(1) == target
            new = hit & ~done
            best[new] = xa.detach()[new]
            done |= hit
            if norm == "linf":
                step = g.sign()
            else:
                step = g / g.flatten(1).norm(dim=1).clamp_min(1e-12).view(-1, 1, 1, 1)
            xa = project(xa.detach() + a * step, x, eps, norm)
    best[~done] = xa[~done]
    return best.detach()


def robust_accuracy(model, x, y, attack, batch=500):
    """attack(model, xb, yb) -> adversarial images. The share of all images that the model classifies correctly
    after the attack (an image already misclassified counts as an error, whatever the attack does)."""
    right = 0
    for i in range(0, len(x), batch):
        xb, yb = x[i:i + batch], y[i:i + batch]
        xa = attack(model, xb, yb)
        with torch.no_grad():
            right += (model(xa).argmax(1) == yb).sum().item()
    return right / len(x)


def smallest_eps(model, x, y, attack, hi=0.5, iters=8):
    """attack(model, x, y, eps) -> adversarial images, where eps is a tensor of one budget per image. For each image
    that is classified correctly, the smallest budget in (0, hi] at which the attack succeeds, found by bisection
    on [0, hi] (iters halvings; the upper end of the last interval is returned); float("inf") if the attack fails
    even at hi; 0.0 for images already misclassified."""
    with torch.no_grad():
        wrong = model(x).argmax(1) != y
    lo_ = torch.zeros(len(x))
    hi_ = torch.full((len(x),), float(hi))
    xa = attack(model, x, y, hi_)
    with torch.no_grad():
        ok_hi = model(xa).argmax(1) != y
    for _ in range(iters):
        mid = (lo_ + hi_) / 2
        xa = attack(model, x, y, mid)
        with torch.no_grad():
            succ = model(xa).argmax(1) != y
        hi_ = torch.where(succ, mid, hi_)
        lo_ = torch.where(succ, lo_, mid)
    out = hi_.clone()
    out[~ok_hi] = float("inf")
    out[wrong] = 0.0
    return out
