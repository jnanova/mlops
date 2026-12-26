# Advanced Machine Learning: the lab

Fifteen lab sessions of two hours, one folder each. Most of them build a method from first principles in NumPy and
then compare it with the library that does the same job (scikit-learn, XGBoost, LightGBM, CatBoost, SHAP). The
real data set is the one of Machine Learning: packaged foods sold in India (Open Food Facts, snapshot of 28
November 2026), Releases 1 and 2. Lab 3 (hidden Markov models) and parts of Labs 2, 5, 6, 8, 9 and 13 to 15 use small
data whose truth is known.

| Folder | Lab | What it does |
|:--|:-:|:--|
| `l01_naive_bayes` | 1 | **the data set comes across**; Gaussian and Bernoulli naive Bayes by hand; the ingredients that give NOVA 4 away; calibration |
| `l02_mixtures_em` | 2 | Gaussian mixtures: the E step and the M step; EM by hand; choosing k by BIC; three kinds of food in the energy |
| `l03_hmm` | 3 | hidden Markov models: the forward and backward passes, posteriors, Viterbi; a packing line that drifts |
| `l04_bayes` | 4 | conjugate priors; empirical Bayes for brands with few products; Bayesian linear regression |
| `l05_kernels` | 5 | kernels and Gram matrices; kernel ridge regression by hand; Nystroem features; kernel PCA |
| `l06_gaussian_processes` | 6 | Gaussian processes by hand (Cholesky); the marginal likelihood; how honest the error bars are |
| `l07_forests` | 7 | bagging by hand; out-of-bag error; random forests and extra trees; max_features |
| `l08_adaboost` | 8 | AdaBoost with stumps by hand; the weights; what label noise does |
| `l09_gradient_boosting` | 9 | gradient boosting from scratch: squared, absolute and logistic loss; the learning rate |
| `l10_xgboost` | 10 | XGBoost's gradients, Hessians, leaf weights and split gain by hand; early stopping; missing values; penalties |
| `l11_lightgbm_catboost` | 11 | histogram splits; LightGBM's leaves; categorical features, target leakage and CatBoost's ordered statistics |
| `l12_tuning_shap_stacking` | 12 | **the ingredient lists help**: oil flags; folds by brand; random search; monotone constraints; SHAP; stacking; the locked test set, once |
| `l13_mlp_numpy` | 13 | a neural network in NumPy: forward pass, backpropagation, the gradient check, mini-batches |
| `l14_autodiff` | 14 | automatic differentiation: a scalar Value class, the graph, backward, a small network trained with it |
| `l15_optimisers` | 15 | SGD, momentum, RMSProp and Adam by hand; a narrow valley; networks against boosting on the tables |

`common/` holds what every lab uses: `labdata.py` (the data set, the locked test set), `mlhelp.py` (the data with
a known truth: moons, a mixture, a packing line), `labplot.py` (the look of the figures), `labtest.py` and
`figcheck.py` (the small test library), and `check_release.py`.

## The data set, and where it comes from

The data set is the one cleaned in Data Wrangling and Visualisation and used in every lab of Machine Learning:
**Release 1**, one checked table of 10,600 products, and **Release 2**, the ingredients, additives and labels as
long tables. It is *clean but not preprocessed*: no gap is filled, nothing is scaled, encoded or split. The locked
test set is the same as in Machine Learning (about one product in five, chosen by the barcode); no lab looks at
it except the last step of Lab 12.

At the start of Lab 1, bring the release across from your lab folder of Machine Learning:

    cd l01_naive_bayes
    make fetch FROM=../../machine-learning_lab

This copies the tables into `release/` and checks them against the reference copy; the check ends with
`RELEASE 1 OK` and `RELEASE 2 OK`. If you do not have them, or they are not right, use the reference copy:
download `advanced-machine-learning_reference_release.tar.gz` from the web notes of this course (or ask your teacher for it), unpack
it beside this folder, and run `make fetch FROM=../../advanced-machine-learning_reference_release`.

## Every lab folder

    make test     run the tests of the lab's program
    make run      run the lab's script (it prints results and saves figures in out/)
    make check    both
    make clean    remove out/ and Python's cache

Each program has steps marked `TODO`: read the step's description in the program, write it, and run `make test`
until its checks pass. Tests stop at the first step that is not written yet and name it.

## Setting up

Python 3.11 or later, and the libraries of `requirements.txt` (`python3 -m pip install -r requirements.txt`):
scikit-learn, pandas, NumPy, SciPy, pyarrow and Matplotlib as in Machine Learning, and now XGBoost, LightGBM,
CatBoost and SHAP. The labs set no more than two threads where a library would take them all; on a shared
computer, `export OMP_NUM_THREADS=2` before a session keeps the machine responsive.
