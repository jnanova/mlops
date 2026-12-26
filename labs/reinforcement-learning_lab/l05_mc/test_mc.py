"""Tests of mc.py (Lab 5). Run: make test (or python3 test_mc.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import rl  # noqa: E402
import mc  # noqa: E402

env = mc.make_env()
V_best, best = mc.exact()
V20, _ = mc.exact(mc.stick_on(20))

# 5.1
state, _ = env.reset(seed=4)
s, a, r = mc.play(env, mc.stick_on(4), state)
check(len(s) == 1 and a == [0] and r[0] in (-1.0, 0.0, 1.0) and s[0] == state, "stick at once: one step")
lens, ok = [], True
for i in range(200):
    state, _ = env.reset(seed=100 + i)
    s, a, r = mc.play(env, mc.stick_on(22), state)        # hit until bust
    lens.append(len(s))
    ok = ok and r[-1] == -1.0 and all(x == 0 for x in r[:-1]) and all(x == 1 for x in a) and s[0] == state
check(ok and max(lens) > 1, "always hit: zeros, then -1 at the bust")
state, _ = env.reset(seed=9)
s, a, r = mc.play(env, mc.stick_on(4), state, first=1)
check(a[0] == 1 and (len(a) == 1 or a[1] == 0), "the first action can be forced")

# 5.2
V, N = mc.mc_predict(env, mc.stick_on(20), 20_000, seed=0)
seen = N > 100
check(N.sum() > 20_000 and N[:4].sum() == 0 and N[12:22, 1:].sum() > 25_000,
      "one count per state visited: more visits than episodes, none below a sum of 4")
err = np.abs(V - V20)[12:22][seen[12:22]]
check(np.all(err < 4.5 / np.sqrt(N[12:22][seen[12:22]])), "estimates within 4.5 standard errors of the exact values")
check(np.isclose(V20[13, 2, 1], -0.27720, atol=1e-5), "the exact value of (13, 2, usable ace) is -0.27720")
check(np.isclose(mc.game_value(best), -0.04311, atol=1e-5) and np.isclose(mc.game_value(mc.stick_on(20)), -0.35011,
                                                                          atol=1e-5),
      "exact values per game: optimal -0.0431, stick on 20 -0.3501")
V2, _ = mc.mc_predict(env, mc.stick_on(20), 2000, seed=5)
V3, _ = mc.mc_predict(env, mc.stick_on(20), 2000, seed=5)
check(np.array_equal(V2, V3), "the same seed, the same estimates")

# 5.3
with rl.Timer() as t:
    Q, pol = mc.mc_es(env, 100_000, seed=1)
agree = (pol[12:22, 1:] == best[12:22, 1:]).sum()
check(agree >= 180, "exploring starts: the policy agrees with the optimal one in %d of 200 states" % agree)
check(Q.shape == (32, 11, 2, 2) and np.all(np.abs(Q) <= 1), "Q in [-1, 1]")
check(np.array_equal(pol[12:22, 1:], Q[12:22, 1:].argmax(axis=3)), "the policy is greedy for Q")
print("  (exploring starts, 100,000 episodes: %.1f s)" % t.seconds)

# 5.4
Qs, pols = mc.mc_soft(env, 100_000, 0.1, seed=1)
agree_s = (pols[12:22, 1:] == best[12:22, 1:]).sum()
check(agree_s >= 170, "epsilon-soft: agrees in %d of 200 states" % agree_s)
check(pols[20, 5, 0] == 0 and pols[12, 10, 0] == 1, "stick on 20, hit 12 against a 10")

# 5.5
r1 = mc.outcomes(env, best, 3000, seed=50)
r2 = mc.outcomes(env, best, 3000, seed=50)
check(np.array_equal(r1, r2) and set(np.unique(r1)) <= {-1.0, 0.0, 1.0}, "the same deals, the same outcomes")
check_eq(mc.paired(r1, r2), (0.0, 0.0, 0.0), "a policy against itself")
r3 = mc.outcomes(env, mc.stick_on(20), 3000, seed=50)
m, lo, hi = mc.paired(r1, r3)
check(lo > 0 and np.isclose(m, (r1 - r3).mean()), "the optimal policy beats sticking on 20 (difference %.3f)" % m)
report("test_mc")
