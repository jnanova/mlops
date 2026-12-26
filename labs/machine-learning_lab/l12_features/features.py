"""features.py (Lab 12): feature engineering inside pipelines. Release 2 joins in.

Release 2 of the data set (Session 8 of Data Wrangling and Visualisation) has the additives of each product as a
long table: one row per product and additive. NOVA 4 is defined by ingredients and additives rather than by
nutrients, so these should help the model of Labs 5 and 6 a great deal. Every step that learns from data (filling
gaps, scaling, encoding categories) goes inside one ColumnTransformer and one pipeline, so that cross-validation
and the test set see it fitted on training rows only.

    NUMERIC, CATEGORY, BRAND           the columns used: seven nutrients; food_group; brand_key
    SKF                                the folds of the cross-fitting of the target encoder (given)
    additive_classes(additives)        for each product code, the sorted list of its distinct additive classes
    multi_hot(lists, min_count)        one 0/1 column per class used by at least min_count products
    build_table(p, additives)          (train, test): products with NOVA, the multi-hot columns, y (given steps)
    preprocessor(parts, add_cols)      the ColumnTransformer for the parts chosen
    ladder(train, valid)               validation ROC AUC as feature families are added one by one
    selected_features(train)           the features an L1-penalised logistic regression keeps (SelectFromModel)
    save_and_load(model, path)         the model written with joblib and read back
"""
import os
import sys

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.feature_selection import SelectFromModel
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, MultiLabelBinarizer, OneHotEncoder, StandardScaler, TargetEncoder

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdata  # noqa: E402

NUMERIC = labdata.NUTRIENTS
CATEGORY = ["food_group"]
BRAND = ["brand_key"]
SKF = StratifiedKFold(5, shuffle=True, random_state=0)   # the folds of the target encoder's cross-fitting


def additive_classes(additives):
    """A Series indexed by code: the sorted list of the distinct, non-missing additive_class values of the code."""
    # TODO 12.1: From a long table to one list per product
    raise NotImplementedError("TODO 12.1")


def multi_hot(lists, min_count=20):
    """MultiLabelBinarizer on a Series of lists; a DataFrame with the index of lists and one int column "add_<class>"
    per class, keeping the classes found in at least min_count rows."""
    # TODO 12.2: Multi-hot columns
    raise NotImplementedError("TODO 12.2")


def build_table(p, additives, min_count=20):
    """(train, test, add_cols). Products with a NOVA group; their additive classes as multi-hot columns (a product
    with none gets an empty list: 0 everywhere); food_group as text with "unknown" for missing; brand_key with
    "unknown"; additives_n as a float; y = 1 for NOVA 4. Split by the locked test set."""
    q = p[p["nova_group"].notna()].copy()
    cls = additive_classes(additives)
    lists = q["code"].map(cls).apply(lambda v: v if isinstance(v, list) else [])
    M = multi_hot(lists, min_count)
    q = pd.concat([q, M], axis=1)
    q["food_group"] = q["food_group"].astype(object).where(q["food_group"].notna(), "unknown")
    q["brand_key"] = q["brand_key"].fillna("unknown")
    q["additives_n"] = q["additives_n"].astype(float)
    q["y"] = (q["nova_group"] == 4).astype(int)
    train, test = labdata.split(q)
    return train, test, list(M.columns)


def preprocessor(parts, add_cols=()):
    """A ColumnTransformer with one transformer for each name in parts:
       "nutrients": NUMERIC through SimpleImputer(strategy="median", add_indicator=True), then
                    FunctionTransformer(np.log1p), then StandardScaler();
       "group":     CATEGORY through OneHotEncoder(handle_unknown="ignore");
       "count":     ["additives_n"] through SimpleImputer(strategy="median", add_indicator=True), StandardScaler();
       "additives": add_cols passed through as they are ("passthrough");
       "brand":     BRAND through TargetEncoder(cv=SKF) (cross-fitted: each row's code comes from the other folds;
                    the fixed folds SKF make the run repeatable).
    Use the names as the transformers' names."""
    # TODO 12.3: One ColumnTransformer for all kinds of columns
    raise NotImplementedError("TODO 12.3")


LADDER = [["nutrients"], ["nutrients", "group"], ["nutrients", "group", "count"],
          ["nutrients", "group", "count", "additives"], ["nutrients", "group", "count", "additives", "brand"]]


def ladder(train, valid, add_cols):
    """A list of validation ROC AUCs, one for each list of parts in LADDER: make_pipeline(preprocessor(parts,
    add_cols), LogisticRegression(max_iter=3000)) fitted on train (y in column "y"), scored on valid."""
    # TODO 12.4: Climbing the ladder: what each family of features adds
    raise NotImplementedError("TODO 12.4")


def selected_features(train, add_cols, C=0.05):
    """The names (get_feature_names_out of the preprocessor, as a list) of the features kept by
    SelectFromModel(LogisticRegression(C=C, l1_ratio=1, solver="liblinear")) in the pipeline
    preprocessor(LADDER[3], add_cols) -> SelectFromModel -> LogisticRegression(max_iter=3000), fitted on train."""
    # TODO 12.5: Let an L1 penalty choose the features
    raise NotImplementedError("TODO 12.5")


def save_and_load(model, path):
    """joblib.dump the fitted model to path, and return joblib.load(path)."""
    # TODO 12.6: Saving a fitted pipeline, and loading it again
    raise NotImplementedError("TODO 12.6")
