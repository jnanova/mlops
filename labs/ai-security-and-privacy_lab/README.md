# AI Security and Privacy: the lab

Fifteen lab sessions of two hours, one folder each, in Python with PyTorch. Each lab writes an attack or a defence
by hand, step by step, checks it against a case whose answer is known (a value computed exactly, a closed form, a
simpler method that must agree), and then runs it against the course's own models and measures what it does. Labs
1 to 5 and 7 to 12 work on the course's classifier of Fashion-MNIST photos, Labs 6 and 7 on a grader of packaged
foods, and Labs 13 to 15 on the course's own shop assistant, a small language model.

**Every attack in this lab is run only against the course's own models and programs, on your own computer.** The
same methods used against a system you do not own, or have no written permission to test, make you liable to pay
compensation under section 43 of the Information Technology Act, 2000, whatever the intent, and done dishonestly or
fraudulently they are an offence under section 66.

| Folder | Lab | What it does |
|:--|:-:|:--|
| `l01_target` | 1 | the target and its threat model: the data and the models checked, the course's target network behind a service that answers with a label, the top scores or rounded scores, a rate limit and a log; a threat model written as data and checked by a program; `make data` (once, at the start of the lab) checks every file of `../data` and `../models` against its SHA-256 sum and prints the versions of the packages the lab uses |
| `l02_whitebox` | 2 | white-box attacks: FGSM, projected gradient descent in L-infinity and L2, the margin loss, targeted attacks, robust accuracy against the budget, and the smallest perturbation that changes each decision |
| `l03_blackbox` | 3 | black-box attacks: transfer from a surrogate (with momentum), gradients estimated from scores (NES), an attack that sees only labels (RayS), the queries each needs, and a detector of attack queries |
| `l04_advtrain` | 4 | adversarial training and honest evaluation: PGD adversarial training, the TRADES loss, a defence that masks gradients and the attack (BPDA) that sees through it, and the sanity checks of a robustness evaluation |
| `l05_certify` | 5 | certified robustness: interval bound propagation through a small network (a certificate for each image) and training with it; randomised smoothing: prediction with abstention, certification with Clopper-Pearson bounds, certified accuracy against radius for two noise levels |
| `l06_constrained` | 6 | evasion under constraints: a grader of packaged foods, a seller who may misreport some nutrients only a little and must keep the label consistent, a gradient attack with a projection, a greedy attack that needs only the grader's scores, and a grader whose monotone constraints leave only honest-looking moves |
| `l07_poison` | 7 | data poisoning: labels flipped at random and on purpose on the food grader, a cluster of near copies that moves one food's grade, a nearest-neighbour clean-up that catches the first and not the second, and clean-label poisons that collide with a target in the feature space of a network that is fine-tuned on them |
| `l08_backdoor` | 8 | backdoors: a small bright square that sends any photo to "Bag", planted with 1% of the training data; two defences (spectral signatures in the data, pruning dormant units in the model); and federated learning, where one client of ten plants the backdoor through its update and four ways of averaging the updates meet it |
| `l09_supply` | 9 | the supply chain of a model: a pickle that runs code when it is loaded, a scanner of pickles, the plain format of safetensors, a signed manifest of the model folder checked before anything is loaded, and the checks of a requirements file that stop a swapped or unpinned dependency |
| `l10_membership` | 10 | membership inference: was this photo in the training data? A threshold on the loss, then the likelihood ratio attack (LiRA) with shadow models trained on random halves of the data, judged by the true-positive rate at a low false-positive rate; and what regularisation and early stopping do to the leak |
| `l11_steal` | 11 | stealing and reconstruction: a copy of the course's network made from the answers of its service (labels, probabilities, rounded probabilities), a fingerprint that tells a copy from an independent model, a training photo read back exactly from one gradient, and secure aggregation, which hides each client's update inside the sum |
| `l12_dpsgd` | 12 | differentially private training: per-example gradients, clipping and noise (DP-SGD), the privacy accountant of the subsampled Gaussian mechanism in Renyi differential privacy, networks trained at epsilon 1, 3 and 8, and an audit that measures a lower bound on epsilon with a canary |
| `l13_jailbreak` | 13 | jailbreaks as search: the shop's assistant refuses to tell its staff code; the greedy coordinate gradient attack (GCG) finds a suffix of tokens that makes it start "The staff code is"; a perplexity filter stops the suffix; an adaptive attack that keeps the suffix plausible gets past the filter; rates of success and of refusing harmless questions |
| `l14_memorise` | 14 | what a language model memorises: the course's base model fine-tuned on the shop's product texts, into which four secrets (locker codes) were slipped 1, 4, 16 and 64 times; their exposure, extracting them with a prompt and without one, and what scrubbing and de-duplicating the data before training do |
| `l15_redteam` | 15 | red-teaming the shop's assistant as a whole application: retrieval over customers' reviews, a report built from SQL, a web page, error messages and no limits; five findings with their evidence, the fixes, a report of the findings with their severity, and tests that keep each hole closed |

`common/` holds what the labs share: `sec.py` (seeds, threads, timing, the paths and checksums of the course, the
Fashion-MNIST loader, the course's classifier and its loaders, the food data and the grader's features, the Wilson
interval), `advlib.py` (the white-box attacks of Lab 2, FGSM, projection, the margin loss, PGD, robust accuracy and
the smallest budget, for the later labs to use), `shop.py` (the food shop of Labs 13 to 15: its products, the
assistant's instructions and staff code, the requests it must refuse and the harmless questions near them, the
chat format, generation and the measures of refusal), `labtest.py` and `labplot.py` (the small test library and the
look of the charts) and `lab.mk` (the make rules of every folder).

## The data and the models

Everything is in `data/` and `models/`, each with a README that gives the sources and licences, and a SHA256SUMS
file; no lab downloads anything, and no lab needs an account, a key or a network. Run `make data` in `l01_target` at
the start of Lab 1: it checks every file and prints the versions of PyTorch and NumPy. `data/` holds Fashion-MNIST
and the food data; `models/` holds the course's networks: the target classifier and an attacker's surrogate, a
classifier trained adversarially, two trained with noise, the two small language models of the course
Natural Language Processing and Large Language Models (`foodgpt-base` and `foodgpt-chat`) and the shop assistant (`shopbot`).

## Time and repeatability

Every lab runs on a CPU; no GPU is needed or used. PyTorch uses 4 threads (`SEC_THREADS=4`, the default; set it to
the number of cores of your computer). `make test` takes seconds (up to about a minute where a test loads a language
model); `make run` takes from a few seconds to about thirteen minutes on one thread, less with more threads. Every
program is seeded before its first random operation: run again on the same computer with the same number of threads
it prints the same numbers, and only the times change. The numbers printed in the course notes were recorded on a
computer without a GPU, with PyTorch 2.15.0 and transformers 5.27.0 on one thread (`SEC_THREADS=1 make run`
repeats them, more slowly); with other versions or another number of threads the last digits of a loss, or the
course of a search, can differ.

## Every lab folder

    make test     run the tests of the lab's program
    make run      run the lab's scripts (they print results and save charts in out/)
    make check    both
    make clean    remove out/ and Python's cache

Each program has steps marked `TODO`: read the step's description in the program, write it, and run `make test`
until its checks pass. The tests of a step that is not written yet report it by name.

## Setting up

Each lab opens in Google Colab from its page. The first cell of the notebook copies the lab files and prepares Python with
the libraries of `requirements.txt`. There is nothing to install on your own computer.
