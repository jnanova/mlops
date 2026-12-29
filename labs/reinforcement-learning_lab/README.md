# Reinforcement Learning: the lab

Fifteen lab sessions of two hours, one folder each, in Python with NumPy, PyTorch and Gymnasium. Each lab writes a
method of reinforcement learning by hand, step by step, checks it against a case whose answer is known (a value
computed exactly, a textbook figure, a simpler method that must agree), and then runs it on an environment and
measures what it learns, over several seeds. The environments are Gymnasium's own (bandits written in NumPy,
FrozenLake, Blackjack, CliffWalking, Taxi, CartPole, MountainCar, Acrobot, Pendulum) and a few of the course's own:
a gridworld, a canteen that restocks a snack shelf, mazes, Connect Four, and a small language model that adds.

| Folder | Lab | What it does |
|:--|:-:|:--|
| `l01_bandits` | 1 | **the data and models come across** (`make data`); the 10-armed testbed; sample averages and constant step sizes; epsilon-greedy, optimistic starts, UCB1, Thompson sampling and the gradient bandit; regret |
| `l02_contextual` | 2 | packaged foods as a contextual bandit; LinUCB; the value of a new policy from logged data: IPS, self-normalised IPS, the direct method, doubly robust |
| `l03_mdp` | 3 | a gridworld as a Gymnasium environment; its model as arrays; policy evaluation by a linear solve; the Bellman optimality check; the canteen's restocking problem; truncated episodes |
| `l04_dp` | 4 | iterative policy evaluation; policy improvement; policy iteration and value iteration; FrozenLake from its own model; the canteen's optimal ordering policy |
| `l05_mc` | 5 | blackjack: episodes, first-visit Monte Carlo prediction, control with exploring starts and with epsilon-soft policies, policies compared on the same deals |
| `l06_offpolicy` | 6 | ordinary and weighted importance sampling; a loop whose importance weights have infinite variance; per-decision importance sampling; a bootstrap interval |
| `l07_td` | 7 | the random walk: TD(0) against Monte Carlo, batch updating, n-step TD, TD(lambda) with eligibility traces |
| `l08_control` | 8 | SARSA, Q-learning and expected SARSA on the cliff and on Taxi; maximisation bias and double Q-learning |
| `l09_planning` | 9 | Dyna-Q on a maze; the blocking maze and Dyna-Q+; Monte Carlo tree search (UCT) for Connect Four |
| `l10_linear` | 10 | state aggregation on the 1,000-state walk; tile coding and semi-gradient SARSA on MountainCar; Baird's counterexample (TD against TDC) |
| `l11_dqn` | 11 | DQN on CartPole: replay, target network, Huber loss, the epsilon schedule; five seeds and the interquartile mean; Double DQN and overestimation |
| `l12_offline` | 12 | learning from logs: behaviour cloning, Q-learning on a fixed data set against conservative Q-learning, DAgger |
| `l13_pg` | 13 | the score of a softmax policy by hand and by autograd; REINFORCE; a learnt baseline and the variance of the gradient; one-step actor-critic |
| `l14_ppo` | 14 | PPO: environments stepped together, GAE by hand, the clipped objective; CartPole, Acrobot, a Gaussian policy on Pendulum; ablations |
| `l15_llm` | 15 | reinforcement learning with verifiable rewards on the course's small language model: answer log-probabilities, verifiers, GRPO's group baseline, the KL penalty, pass@k |

`common/` holds what the labs share: `rl.py` (seeds, threads, environments, evaluation, statistics such as
bootstrap intervals and the interquartile mean, timing, and the paths and checksums of the course), `envs.py` (the
course's gridworld and canteen, complete, for Lab 4 onwards, and the model of a toy-text environment as arrays),
`labtest.py` and `labplot.py` (the small test library and the look of the charts) and `lab.mk` (the make rules of
every folder).

## The data and the models

Everything is in `data/` and `models/`, each with a README that gives the sources and licences, and a SHA256SUMS
file; no lab downloads anything. Run `make data` in `l01_bandits` at the start of Lab 1: it checks the files and
prints the versions of PyTorch, Gymnasium and NumPy. `data/foods.csv` is the data of Lab 2. `models/` holds two
small networks that the course trained: the CartPole expert of Lab 12 and the adder of Lab 15.

## Time and repeatability

Every lab runs on a CPU; no GPU is needed or used. PyTorch runs on one thread (`RL_THREADS=1`, the default), which is
the fastest setting for the small networks of the course and makes the results the same on every run. `make test`
takes seconds (up to about half a minute in Labs 5 and 11 to 15); `make run` takes from a few seconds to about three
minutes in Labs 1 to 10 and about 4 to 13 minutes in Labs 11 to 15, which train networks. Every program is seeded before its first random operation: run again
on the same computer it prints the same numbers, and only the times change. The numbers printed in the course notes
were recorded on a computer without a GPU, with PyTorch 2.15.0, Gymnasium 1.4.0 and NumPy 2.5.3; with other versions
the last digits of a loss, or the course of a run, can differ.

## Every lab folder

    make test     run the tests of the lab's program
    make run      run the lab's script (it prints results and saves charts in out/)
    make check    both
    make clean    remove out/ and Python's cache

Each program has steps marked `TODO`: read the step's description in the program, write it, and run `make test`
until its checks pass. The tests of a step that is not written yet report it by name.

## Setting up

Each lab opens in Google Colab from its page. The first cell of the notebook copies the lab files and prepares Python with
the libraries of `requirements.txt`. There is nothing to install on your own computer.
