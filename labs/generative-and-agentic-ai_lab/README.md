# Generative and Agentic AI: the lab

Fifteen lab sessions of two hours, one folder each, in Python with PyTorch. Each lab writes a method by hand, step
by step, checks it against a case whose answer is known (a value computed exactly, a closed form, a simpler method
that must agree), and then runs it and measures what it does. Labs 1 to 9 work on images (Fashion-MNIST), on
two-dimensional point clouds and on a table of packaged foods; Labs 10 to 15 build agents that use the tools of a
small food shop, with the course's own language models.

| Folder | Lab | What it does |
|:--|:-:|:--|
| `l01_vae` | 1 | **the data and models checked** (`make data`); a variational autoencoder: the Gaussian KL, the reparameterisation, the ELBO, a 2-D latent map, interpolation, the importance-weighted likelihood |
| `l02_gan` | 2 | GANs: the discriminator's loss, the saturating and non-saturating generator losses, the gradient penalty, mode collapse on a ring of eight Gaussians, a small DCGAN |
| `l03_flow` | 3 | a RealNVP flow (affine coupling, exact likelihood) on two moons; the Fréchet distance, precision and recall, and memorisation checks, on sets of known quality |
| `l04_ddpm` | 4 | DDPM: linear and cosine schedules, the closed-form forward process, the noise-prediction loss, ancestral sampling; a 2-D spiral and Fashion-MNIST |
| `l05_samplers` | 5 | the course's flow model read as a velocity, a noise predictor and a score; Euler, Heun, DDIM and stochastic samplers; quality against the number of steps |
| `l06_flowmatch` | 6 | conditional flow matching on 2-D data; couplings by optimal transport; the straightness of paths; reflow |
| `l07_guidance` | 7 | classifier-free guidance: the scale against quality, faithfulness and diversity; guidance away from a class; guidance by a classifier |
| `l08_latent` | 8 | generation in the latent space of the course's autoencoder; inpainting; SDEdit; inversion of the ODE and editing by it |
| `l09_synthetic` | 9 | synthetic tables of foods' nutrients: fidelity, utility and privacy; model collapse over generations; a green-list watermark on a language model's text |
| `l10_loop` | 10 | the agent loop from nothing: tool schemas and their checking, parsing calls, the loop, a taxonomy of failures |
| `l11_calls` | 11 | a grammar for tool calls and constrained decoding; self-consistency and a verifier; a fixed workflow against the agent |
| `l12_rft` | 12 | pass@k; rejection sampling, rationalisation and one round of fine-tuning that teaches the agent new wordings from its own verified attempts |
| `l13_mcp` | 13 | a Model Context Protocol server and client by hand (JSON-RPC over a pipe, revision 2026-07-28); an orchestrator with worker agents |
| `l14_eval` | 14 | evaluating agents: pass^k, bootstrap intervals, paired comparisons, reworded questions, checks of trajectories |
| `l15_security` | 15 | indirect prompt injection through product data; an allow-list, confirmation by the user and a check of where arguments came from; utility and attack success |

`common/` holds what the labs share: `gen.py` (seeds, threads, timing, the paths and checksums of the pack, the
Fashion-MNIST loader, 2-D point clouds, the course's U-Net, classifier and autoencoder and their loaders, the
Fréchet distance in the classifier's features), `agent.py` (the food shop: its catalogue, its tools and their JSON
schemas, the tasks and their checks, the scripted expert, the chat format of the agent models, a generator with a
key-value cache, and the agent loop of Lab 10 for the later labs), `labtest.py` and `labplot.py` (the small test
library and the look of the charts) and `lab.mk` (the make rules of every folder).

## The data and the models

Everything is in `data/` and `models/`, each with a README that gives the sources and licences, and a SHA256SUMS
file; no lab downloads anything, and no lab needs an account, a key or a network. Run `make data` in `l01_vae` at
the start of Lab 1: it checks the files and prints the versions of PyTorch and transformers. `data/` holds
Fashion-MNIST and the food data; `models/` holds the course's small networks: an image classifier, an autoencoder
and a flow model of Fashion-MNIST, two language models of Natural Language Processing and Large Language Models (`foodgpt-base` and `foodgpt-chat`), and two
agent models fine-tuned from `foodgpt-chat` on conversations with the food shop's tools (`foodagent` and
`foodagent-weak`).

## Time and repeatability

Every lab runs on a CPU; no GPU is needed or used. PyTorch uses 4 threads (`GEN_THREADS=4`, the default; set it to
the number of cores of your computer). `make test` takes seconds (up to about a minute in Labs 8, 12 and 13);
`make run` takes from under a minute to about a quarter of an hour on one thread, less with more threads (the longest
are the labs that train or sample image models or that run an agent on many tasks). Every program is seeded before its first random operation: run again on the same computer with the
same number of threads it prints the same numbers, and only the times change. The numbers printed in the course
notes were recorded on a computer without a GPU, with PyTorch 2.15.0 and transformers 5.27.0 on one thread
(`GEN_THREADS=1 make run` repeats them, more slowly); with other versions or another number of threads the last
digits of a loss, or the course of a run, can differ.

## Every lab folder

    make test     run the tests of the lab's program
    make run      run the lab's scripts (they print results and save charts in out/)
    make check    both
    make clean    remove out/ and Python's cache

Each program has steps marked `TODO`: read the step's description in the program, write it, and run `make test`
until its checks pass. The tests of a step that is not written yet report it by name.

## Setting up

Python 3.11 or later, `make`, and the libraries of `requirements.txt`: PyTorch, transformers, NumPy, pandas, SciPy,
scikit-learn and Matplotlib (`python3 -m pip install -r requirements.txt`). The CPU build of PyTorch is enough.
