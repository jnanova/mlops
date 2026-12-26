"""tune.py (Lab 12): from a good model to a final one. Saturated fat again, now with what the ingredient lists say
about the oils and fats in each product (Release 2).

The model of Lab 11 errs most on oils and fats, because the nutrients do not say WHICH fat a product holds: palm
oil and ghee are mostly saturated, sunflower oil is not. Flags from the ingredient list fix much of that. Then
the steps that turn a good model into a final one: an honest cross-validation (products of one brand are alike, so
they must not sit on both sides of a fold), a random search over the settings, a monotone constraint that the
model must respect, SHAP values that explain single predictions, a stack of different models, and one look at the
locked test set at the very end.

    NUMERIC, OILS                  the seven nutrients of Lab 11; the oil flags and the words that set them
    frames(p, ing)                 (A, ya, V, yv, T, yt): A and V as in Lab 11, T the locked test set (given)
    oil_flags(codes, ing)          a 0/1 DataFrame: has_list, and one column oil_<name> for every entry of OILS
    oils_table(A, ya, V, yv)       LightGBM with and without the oil flags: validation R squared
    cv_table(X, y, brands)         five-fold R squared with KFold (shuffled) and with GroupKFold by brand
    search(X, y, brands, n_iter)   RandomizedSearchCV over LightGBM settings, folds by brand
    monotone_fit(X, y, feature)    LightGBM whose prediction can only rise with the given feature
    shap_values(model, X)          SHAP values of a tree model, and the check that they add up to the prediction
    stack(X, y)                    a StackingRegressor of LightGBM, a random forest and ridge regression
    final_test(model, A, ya, V, yv, T, yt)  refit on A and V together, then score once on T
"""
import os
import sys

import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.ensemble import RandomForestRegressor, StackingRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import RidgeCV
from sklearn.model_selection import GroupKFold, KFold, RandomizedSearchCV, cross_val_score, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdata  # noqa: E402

NUMERIC = ["fat", "carbohydrates", "sugars", "protein", "salt", "energy_kcal", "fibre"]
OILS = {"palm": "palm", "coconut": "coconut", "ghee_butter": "ghee|butter|milk fat|cream",
        "vanaspati": "vanaspati|hydrogenated|margarine|shortening", "groundnut": "groundnut|peanut",
        "sunflower": "sunflower", "soybean": "soya|soybean", "cocoa": "cocoa butter|cocoa solids|chocolate"}
BASE = dict(n_estimators=400, learning_rate=0.05, verbose=-1, random_state=0, n_jobs=2)


def frames(p, ing):
    """Given: the split of Lab 11 (A to fit, V to validate) and the locked test set T, each with NUMERIC, the oil
    flags (columns "has_list" and "oil_<name>") and "brand", and the saturated fat of every product."""
    tr, te = labdata.split(p)
    cols = NUMERIC[:6] + ["saturated_fat"]
    d, t = labdata.complete(tr, cols), labdata.complete(te, cols)
    A, V = train_test_split(d, test_size=0.25, random_state=0)

    def one(x):
        f = pd.concat([x[NUMERIC], oil_flags(x["code"], ing)], axis=1)
        return f.assign(brand=x["brand_key"].fillna("(none)").astype(str)), x["saturated_fat"].to_numpy()
    (XA, ya), (XV, yv), (XT, yt) = one(A), one(V), one(t)
    return XA, ya, XV, yv, XT, yt


def oil_flags(codes, ing):
    """codes: a Series of barcodes (any index). ing: the ingredients table of Release 2 (code, rank, ingredient,
    percent). Return a DataFrame with the index of codes and the int columns "has_list" (1 if the product has any
    row in ing) and "oil_<name>" for every name in OILS (1 if any of its ingredients contains the regular
    expression OILS[name])."""
    # TODO 12.1: Oil flags from the ingredient list
    raise NotImplementedError("TODO 12.1")


def features(X, oils=True):
    """Given: the model's columns (NUMERIC, and the oil flags if oils), without "brand"."""
    return X[[c for c in X.columns if c in NUMERIC or (oils and (c == "has_list" or c.startswith("oil_")))]]


def oils_table(A, ya, V, yv):
    """A Series, index "nutrients only", "nutrients and oil flags": the validation R squared of an
    LGBMRegressor(**BASE) fitted on features(A, False) and on features(A, True)."""
    # TODO 12.2: What the oil flags are worth
    raise NotImplementedError("TODO 12.2")


def cv_table(X, y, brands):
    """A Series, index "KFold, shuffled", "GroupKFold by brand": the mean five-fold R squared
    (cross_val_score) of LGBMRegressor(**BASE) on X, with KFold(5, shuffle=True, random_state=0) and with
    GroupKFold(5) and groups=brands."""
    # TODO 12.3: Folds that keep a brand together
    raise NotImplementedError("TODO 12.3")


SPACE = {"num_leaves": [7, 15, 31, 63], "learning_rate": [0.02, 0.05, 0.1], "n_estimators": [200, 400, 800],
         "min_child_samples": [5, 10, 20, 50], "colsample_bytree": [0.6, 0.8, 1.0], "reg_lambda": [0.0, 1.0, 10.0]}


def search(X, y, brands, n_iter=12):
    """RandomizedSearchCV(LGBMRegressor(verbose=-1, random_state=0, n_jobs=2), SPACE, n_iter=n_iter,
    cv=GroupKFold(5), random_state=0), fitted with groups=brands. Return the fitted search."""
    # TODO 12.4: A random search, with folds by brand
    raise NotImplementedError("TODO 12.4")


def monotone_fit(X, y, feature="fat", params=None):
    """An LGBMRegressor(**(params or BASE)) with monotone_constraints 1 for the column named feature and 0 for
    every other column of X (all 0 when feature is None: no constraint), fitted on X, y. Return the fitted model."""
    # TODO 12.5: A monotone constraint: more fat never means less saturated fat
    raise NotImplementedError("TODO 12.5")


def sweep(model, X, feature, values):
    """Given: for every row of X, the predictions with X[feature] set to each of values in turn (rows of X, one
    column per value): the individual conditional expectation curves."""
    return np.column_stack([model.predict(X.assign(**{feature: v})) for v in values])


def shap_values(model, X):
    """With explainer = shap.TreeExplainer(model): S = explainer.shap_values(X) (rows x columns) and base =
    explainer.expected_value (a float). Return (S, base, gap), where gap is the largest absolute difference between
    base + S.sum(axis=1) and model.predict(X)."""
    # TODO 12.6: SHAP values, and the check that they add up
    raise NotImplementedError("TODO 12.6")


def stack(X, y, params=None):
    """A StackingRegressor with estimators ("lgbm", LGBMRegressor(**(params or BASE))), ("forest",
    RandomForestRegressor(300, min_samples_leaf=2, random_state=0, n_jobs=2)) and ("ridge", a pipeline of
    SimpleImputer(add_indicator=True), StandardScaler() and RidgeCV(), since ridge regression cannot take a missing
    fibre), a RidgeCV() as final_estimator and cv=5, fitted on X, y. Return the fitted stack."""
    # TODO 12.7: A stack of three different models
    raise NotImplementedError("TODO 12.7")


def final_test(model, A, ya, V, yv, T, yt):
    """clone(model), fitted on A and V together (pd.concat, np.concatenate). Return (fitted model, R squared on T,
    mean absolute error on T). This is the only time in the course that T is used."""
    # TODO 12.8: The locked test set, once
    raise NotImplementedError("TODO 12.8")
