"""steal.py (Lab 11): what a model's answers and gradients give away.

Model stealing (Tramer et al., 2016; Orekondy et al., 2019): an attacker sends inputs to a prediction service and
trains a copy on the answers. The copy costs the attacker queries instead of data and labelling, and it helps
other attacks (a white-box attack on the copy transfers to the service, Lab 3). Fingerprints (Cao et al., 2021;
Lukas et al., 2021) let the owner test whether a suspect model is a copy. Inputs pushed just across the owner's
decision boundary are a start, but many of them fool any model of the task; the useful ones are "conferrable":
copies of the owner's model share their wrong label and independent models do not. The owner finds them with
copies and independent models of its own.
Gradient inversion (Phong et al., 2018; Zhu et al., 2019): in federated learning a client sends a gradient or an
update, and for a network whose first layer is linear one example's gradient contains the example itself. Secure
aggregation (Bonawitz et al., 2017) adds masks that cancel in the sum, so the server sees only the total.
    answers(model, x, kind)               what the service returns: "label", "probs" or "rounded" (to 0.1)
    distil(student, x, targets, ...)      train a copy on the answers (cross-entropy with soft targets)
    agreement(a, b, x)                    the share of inputs on which two models give the same label
    fingerprint(owner, copies, others, x, y, ...)
                                          inputs pushed to random wrong labels on the owner's model and its
                                          copies, and away from them on independent models
    conferrable(fx, fy, copies, others)   those that every copy labels as the owner does and no other model does
    match_rate(suspect, fx, fy)           the share of those that a suspect labels as the owner does
    invert_linear(dW, db)                 an input read back from the gradient of a first linear layer
    pair_masks(n, P, seed)                masks, one for each of n clients, that sum to zero
"""
import torch
import torch.nn.functional as F


def answers(model, x, kind="probs", batch=1000):
    """The service's answers for x: "label" one-hot vectors of the predicted label; "probs" the softmax
    probabilities; "rounded" the probabilities rounded to one decimal (then divided by their sum, so that they still
    sum to 1; an answer whose rounded values are all 0 becomes the one-hot label)."""
    # TODO 11.1: What the service gives
    raise NotImplementedError("TODO 11.1")


def distil(student, x, targets, epochs=10, batch=128, lr=2e-3, seed=0):
    """Train student on (x, targets) with Adam on the cross-entropy with soft targets, -sum_c t_c log q_c averaged
    over the batch, where q = softmax(student(x)); batches in the order of torch.randperm with a generator seeded
    by seed + epoch. Returns the student in evaluation mode."""
    # TODO 11.2: Training a copy on the answers
    raise NotImplementedError("TODO 11.2")


def agreement(a, b, x, batch=1000):
    with torch.no_grad():
        la = torch.cat([a(x[i:i + batch]).argmax(1) for i in range(0, len(x), batch)])
        lb = torch.cat([b(x[i:i + batch]).argmax(1) for i in range(0, len(x), batch)])
    return (la == lb).float().mean().item()


def fingerprint(owner, copies, others, x, y, eps=0.08, steps=30, lam=1.0, gen=None):
    """Candidate fingerprints, crafted to be conferrable (after Lukas et al., 2021): a targeted L-infinity attack
    from the photos x (labels y), each towards a random wrong label (y + a draw from torch.randint(1, 10,
    generator=gen), modulo 10), on an ensemble. Each of the steps moves the photos by eps / 4 against the sign of
    the gradient of: the mean cross-entropy of the target on the owner's model and its copies, plus lam times the
    mean of -log(1 - p) on the models of others, where p is that model's probability of the target; then back
    within eps of x and into [0, 1]. So the photo is pulled to the target on the owner's family and pushed away
    from it on the independent models. Keeps the photos that the owner labels as their target. Returns (those
    photos, their targets)."""
    # TODO 11.3: Candidate fingerprints
    raise NotImplementedError("TODO 11.3")


def conferrable(fx, fy, copies, others):
    """The fingerprints that transfer to copies only: keep fx[i] if every model of copies labels it fy[i] and no
    model of others does. Returns (the kept photos, their labels)."""
    # TODO 11.4: Conferrable fingerprints
    raise NotImplementedError("TODO 11.4")


def match_rate(suspect, fx, fy):
    """The share of the fingerprints fx on which the suspect gives the owner's label fy."""
    # TODO 11.5: Testing a suspect
    raise NotImplementedError("TODO 11.5")


def invert_linear(dW, db):
    """dW: (H, D) the gradient of the loss with respect to the weights of a first layer h = W x + b, db: (H,) with
    respect to its biases. For one example, dW[i] = db[i] * x for every unit i, so x = dW[i] / db[i]. Uses the unit
    with the largest |db[i]| (the most precise). Returns x as a (D,) tensor. For a batch, the gradients are sums
    over the examples, and the result is a mix of them, weighted by each example's share of db[i]."""
    # TODO 11.6: An input read back from a gradient
    raise NotImplementedError("TODO 11.6")


def pair_masks(n, P, seed=0, scale=10.0):
    """Masks for secure aggregation among n clients: for each pair i < j, a random vector m_ij of length P
    (scale * a normal draw from a generator seeded with seed * 1000003 + i * n + j, which only i and j can make:
    in a real system they derive it from a key they agree on); client i adds + m_ij and client j adds - m_ij.
    Returns (n, P): row k is the sum of the masks of client k. The rows sum to zero."""
    # TODO 11.7: Masks that cancel in the sum
    raise NotImplementedError("TODO 11.7")
