# Machine Learning: the lab

Fifteen lab sessions of two hours, one folder each, on scikit-learn. Labs 1 and 2 use small data sets whose truth
is known; from Lab 3 on, every lab uses **one real data set**: packaged foods sold in India (Open Food Facts,
snapshot of 28 November 2026), cleaned and documented in the course Data Wrangling and Visualisation, which runs
alongside this one.

| Folder | Lab | What it does |
|:--|:-:|:--|
| `l01_estimators` | 1 | the estimator interface: fit, predict, score; a regressor of your own; under- and overfitting |
| `l02_least_squares` | 2 | least squares three ways; gradient descent; conditioning; the first pipeline |
| `l03_handoff` | 3 | **the data set arrives** (Release 1); the test set is locked; energy from the macronutrients |
| `l04_logistic` | 4 | logistic regression: Nutri-Score D or E; odds ratios; thresholds; five grades (softmax) |
| `l05_neighbours` | 5 | k nearest neighbours: ultra-processed (NOVA 4) or not; scaling; k; similar products |
| `l06_metrics` | 6 | confusion matrix, precision and recall, ROC and PR curves, calibration, costs |
| `l07_curves` | 7 | bias and variance measured; learning curves; validation curves |
| `l08_regularisation` | 8 | ridge, lasso, elastic net; 83 features and 200 products; L1-penalised logistic regression |
| `l09_validation` | 9 | k-fold, stratified and grouped cross-validation; leakage; grid and random search; nesting |
| `l10_trees` | 10 | decision trees: can a tree rediscover the Nutri-Score? pruning; importances |
| `l11_svm` | 11 | support vector machines: margins, kernels, the grid of C and gamma, regression |
| `l12_features` | 12 | **Release 2 joins in**: ColumnTransformer, encoders, imputation, selection, saving a model |
| `l13_clustering` | 13 | k-means by hand and in scikit-learn; choosing k; hierarchical clustering and dendrograms |
| `l14_dbscan` | 14 | DBSCAN: moons, core points, the k-distance plot, noise as a signal; HDBSCAN |
| `l15_pca_dimensions` | 15 | principal components; maps with t-SNE and UMAP; the curse of dimensionality, measured |

`common/` holds what every lab uses: `labdata.py` (the data set, the locked test set), `mlhelp.py` (the data with
a known truth), `labplot.py` (the look of the figures), `labtest.py` and `figcheck.py` (the small test library),
and `check_release.py`.

## The data set, and where it comes from

The lab does not clean data: that is the work of Data Wrangling and Visualisation. Its Sessions 1 to 4 (Weeks 1 and 2) turn the raw export
into **Release 1**, one checked table of 10,600 products; its Session 8 (Week 4) adds **Release 2**, the
ingredients, additives and labels as long tables. The release is *clean but not preprocessed*: no gap is filled,
nothing is scaled, encoded or split. Filling, scaling, encoding and splitting are modelling decisions, made here
inside scikit-learn pipelines, so that they are learnt from training data only.

At the start of Lab 3 (Week 3), bring your release across:

    cd l03_handoff
    make fetch FROM=../../data-wrangling_lab

This copies the tables into `release/` and checks them against the reference copy; the check ends with
`RELEASE 1 OK` (and `RELEASE 2 OK` from Week 4 on). If you have not made the release, or yours is not ready or not
right, use the reference copy: download `machine-learning_reference_release.tar.gz` from the web notes of this course (or
ask your teacher for it), unpack it beside this folder, and run `make fetch FROM=../../machine-learning_reference_release`.
Release 2 is needed from Lab 12.

## Every lab folder

    make test     run the tests of the lab's program
    make run      run the lab's script (it prints results and saves figures in out/)
    make check    both
    make clean    remove out/ and Python's cache

Each program has steps marked `TODO`: read the step's description in the program, write it, and run `make test`
until its checks pass. Tests stop at the first step that is not written yet and name it.

## Setting up

Python 3.11 or later, and the libraries of `requirements.txt` (`python3 -m pip install -r requirements.txt`).
`umap-learn` is used only for two maps of Lab 15; every test passes without it.
