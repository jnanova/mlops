"""bandits.py (Lab 1): the k-armed bandit, played by many independent runs at once.

Every function works on R runs side by side: q, n and h are arrays (R, k), one row per run; a and r are arrays (R,),
the action and the reward of each run at this step. A run is one learner facing its own bandit.

    Testbed(runs, k, rng, shift=0.0)   R bandits with k arms; the true values of the arms of each are drawn from
                                       N(shift, 1) and a pull of arm a pays N(q*_a, 1)          (given)
    BernoulliBandit(runs, p, rng)      R copies of one bandit whose arm a pays 1 with probability p[a] (given)
    argmax_random(x, rng)              the index of the largest value of each row, ties broken at random
    update(q, n, a, r, alpha=None)     one incremental update of the estimates: sample averages, or constant alpha
    eps_greedy(q, eps, rng)            a random arm with probability eps, else a greedy one
    ucb(q, n, t, c, rng)               UCB1: an arm never tried, else the largest q + c sqrt(ln t / n)
    thompson_gauss(s, n, rng)          Thompson sampling for rewards N(q*, 1) with the prior N(0, 1)
    thompson_bernoulli(wins, n, rng)   Thompson sampling for 0/1 rewards with the prior Beta(1, 1)
    softmax(h)                         the policy of the gradient bandit: pi = exp(h) / sum exp(h)
    sample(pi, rng)                    one arm per run, drawn from the probabilities pi                  (given)
    gradient_update(h, a, r, baseline, alpha)   one step of the gradient bandit
    regret(true_means, actions)        the cumulative regret of each run, step by step
"""
import numpy as np


class Testbed:
    """R independent k-armed bandits (Sutton and Barto, Section 2.3)."""

    def __init__(self, runs, k, rng, shift=0.0):
        self.rng = rng
        self.means = rng.normal(shift, 1.0, size=(runs, k))
        self.best = self.means.argmax(axis=1)

    def pull(self, a):
        """a: one arm per run. Returns one reward per run."""
        m = self.means[np.arange(len(a)), a]
        return m + self.rng.normal(0.0, 1.0, size=len(a))


class BernoulliBandit:
    """R copies of a bandit whose arm a pays 1 with probability p[a] and 0 otherwise."""

    def __init__(self, runs, p, rng):
        self.rng = rng
        self.p = np.asarray(p, dtype=float)
        self.means = np.tile(self.p, (runs, 1))
        self.best = self.means.argmax(axis=1)

    def pull(self, a):
        return (self.rng.random(len(a)) < self.p[a]).astype(float)


def argmax_random(x, rng):
    """x: (R, k). The index of the largest entry of each row; where several entries tie for the largest, one of
    them chosen at random (np.argmax would always take the first, which biases a learner towards arm 0)."""
    # TODO 1.1: Ties broken at random
    raise NotImplementedError("TODO 1.1")


def update(q, n, a, r, alpha=None):
    """Updates in place the estimate of the arm a of each run after the reward r:
    n[a] += 1, then q[a] += step * (r - q[a]), with step = 1 / n[a] (the sample average) when alpha is None,
    else the constant alpha (a weighted average that forgets old rewards). Returns nothing."""
    # TODO 1.2: The incremental update
    raise NotImplementedError("TODO 1.2")


def eps_greedy(q, eps, rng):
    """For each run: with probability eps an arm chosen uniformly at random, otherwise a greedy arm (ties at
    random). Returns an array (R,) of arms."""
    # TODO 1.3: Epsilon-greedy
    raise NotImplementedError("TODO 1.3")


def ucb(q, n, t, c, rng):
    """UCB1 at step t (counted from 1): for each run, an arm not yet tried if there is one (at random among them),
    else the arm with the largest upper bound q + c * sqrt(ln t / n) (ties at random)."""
    # TODO 1.4: Upper confidence bounds
    raise NotImplementedError("TODO 1.4")


def thompson_gauss(s, n, rng):
    """Thompson sampling for rewards N(q*, 1) with the prior N(0, 1) on each q*: given the sums s and counts n of
    the rewards of each arm, the posterior of q* is N(s / (n + 1), 1 / (n + 1)). Draw one value from the posterior of
    every arm of every run and return the arm with the largest draw."""
    # TODO 1.5: Thompson sampling for normal rewards
    raise NotImplementedError("TODO 1.5")


def thompson_bernoulli(wins, n, rng):
    """Thompson sampling for rewards of 0 or 1 with the prior Beta(1, 1) (uniform): the posterior of the paying
    rate of an arm with `wins` ones in n pulls is Beta(1 + wins, 1 + n - wins). Draw from every posterior and return
    the arm with the largest draw."""
    # TODO 1.6: Thompson sampling for 0/1 rewards
    raise NotImplementedError("TODO 1.6")


def softmax(h):
    """h: preferences (R, k). Returns the probabilities exp(h) / sum exp(h) of each row, computed without
    overflow (subtract the largest preference of the row first)."""
    # TODO 1.7: Softmax of the preferences
    raise NotImplementedError("TODO 1.7")


def gradient_update(h, a, r, baseline, alpha):
    """One step of the gradient bandit (Sutton and Barto, Section 2.8), in place: with pi = softmax(h) and the
    indicator 1[b = a], h[b] += alpha * (r - baseline) * (1[b = a] - pi[b]) for every arm b of every run.
    baseline is an array (R,) (the average reward so far) or 0."""
    # TODO 1.8: The gradient bandit's update
    raise NotImplementedError("TODO 1.8")


def regret(true_means, actions):
    """true_means: (R, k); actions: (T, R), the arm of each run at each step. Returns (T, R): the cumulative regret
    after each step, the sum over the steps so far of (the best mean - the mean of the arm played)."""
    # TODO 1.9: Regret
    raise NotImplementedError("TODO 1.9")


def sample(pi, rng):
    """pi: probabilities (R, k). One arm per row, drawn from that row's probabilities.                  (given)"""
    u = rng.random((pi.shape[0], 1))
    return np.minimum((np.cumsum(pi, axis=1) < u).sum(axis=1), pi.shape[1] - 1)


def play(bandit, choose, steps, k, rng, alpha=None, q0=0.0, learn="average"):
    """Plays `steps` steps of every run of `bandit` with a rule choose(state, t) -> arms, where state holds the arrays
    q (estimates, starting at q0), n (counts), s (sums of rewards) and h (preferences), and the scalar baseline.
    learn: "average" (update q with step 1/n or alpha), "gradient" (the gradient bandit with alpha and a baseline)
    or "gradient_nobase". Returns (actions, rewards), each (steps, R).                                   (given)"""
    R = bandit.means.shape[0]
    st = {"q": np.full((R, k), float(q0)), "n": np.zeros((R, k)), "s": np.zeros((R, k)), "h": np.zeros((R, k)),
          "baseline": np.zeros(R)}
    acts, rews = np.zeros((steps, R), dtype=int), np.zeros((steps, R))
    for t in range(1, steps + 1):
        a = choose(st, t)
        r = bandit.pull(a)
        rows = np.arange(R)
        st["s"][rows, a] += r
        if learn == "average":
            update(st["q"], st["n"], a, r, alpha)
        else:
            st["n"][rows, a] += 1
            base = st["baseline"] if learn == "gradient" else np.zeros(R)
            gradient_update(st["h"], a, r, base, alpha)
            st["baseline"] += (r - st["baseline"]) / t
        acts[t - 1], rews[t - 1] = a, r
    return acts, rews
