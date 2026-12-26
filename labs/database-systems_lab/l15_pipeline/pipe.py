"""pipe.py (Lab 15): the Python side of the pipeline. The data stays in the database; Python reads exactly what a
step needs, with parameters, and writes its results back.

    prepare(conn)                          runs features.sql as far as it is written (given)
    snapshot(conn, name)                   freezes l15.features into a table, with a hash of its content
    load(conn, snap, split, part)          the rows of a snapshot in one part of a split, as a DataFrame
    fit(df) / version(model, content, rows)   a model and its version string (given)
    store_predictions(conn, version, codes, p)   predictions written back, keyed by code and model version
"""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdb  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
FEATURES = ["energy_kcal", "fat", "carbohydrates", "sugars", "protein", "salt", "additives", "ingredients"]


def prepare(conn):
    return labdb.script_until_todo(conn, os.path.join(HERE, "features.sql"))


def snapshot(conn, name):
    """Freeze l15.features: CREATE TABLE l15.snap_NAME AS SELECT * FROM l15.features ORDER BY code (name is checked
    to be a word: name.isidentifier()); compute its content hash in SQL as md5(string_agg(t::text, E'\\n' ORDER BY
    t.code)) over the rows t of the new table, and its row count; insert (name, rows, content) into
    l15.snapshot_log; commit; return the content hash."""
    # TODO 15.4: A snapshot and its content hash
    raise NotImplementedError("TODO 15.4")


def load(conn, snap, split, part):
    """The rows of the snapshot l15.snap_SNAP in one part ('train' or 'test') of a split view (l15.hash_split or
    l15.time_split, named by split: 'hash' or 'time'), ordered by code, as a DataFrame (labdb.df). The part is a
    parameter (%s); the table names, which cannot be parameters, are checked: snap.isidentifier() and split in
    ('hash', 'time')."""
    # TODO 15.5: Reading one part of a snapshot
    raise NotImplementedError("TODO 15.5")


def fit(df):
    """Given: a logistic regression on the features (missing values filled with the training medians, then
    standardised), fitted on df."""
    from sklearn.impute import SimpleImputer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    m = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), LogisticRegression(max_iter=2000))
    return m.fit(df[FEATURES].astype(float), df.y)


def version(model, content, rows):
    """Given: a version string for a model: its kind, and a short hash of its settings, of the content hash of the
    snapshot and of which rows of it were used (for example "hash train"). The same model trained on the same rows
    of the same data has the same version; anything else, another one."""
    params = json.dumps(model.get_params(deep=True), sort_keys=True, default=str)
    return "logreg-" + hashlib.sha256((params + content + rows).encode()).hexdigest()[:12]


def predict(model, df):
    """Given: the probability of y = 1 for each row."""
    return model.predict_proba(df[FEATURES].astype(float))[:, 1]


def store_predictions(conn, version, codes, p):
    """Write (code, version, p) for each code into l15.prediction with one executemany of an INSERT ... ON CONFLICT
    (code, model_version) DO UPDATE SET p = EXCLUDED.p, scored_at = now(), so that scoring again replaces the old
    rows instead of failing; commit. p values are NumPy floats: convert each with float()."""
    # TODO 15.6: Predictions back into the database, with the model's version
    raise NotImplementedError("TODO 15.6")
