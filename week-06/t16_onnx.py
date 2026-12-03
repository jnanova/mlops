"""T16 demonstration (optional): convert two models to ONNX and compare them with the originals.

It needs its own environment, made from requirements-onnx-demo.txt (Week 06 Code folder).
Run in a folder that contains "default of credit card clients.xls".
"""
import time

import numpy as np
import onnxruntime
import pandas as pd
from skl2onnx import to_onnx
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

df = pd.read_excel("default of credit card clients.xls", header=1)
df = df.rename(columns={"default payment next month": "default"})
X = df.drop(columns=["ID", "SEX", "default"])     # the 22 inputs of Lab 3
y = df["default"]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42)
# The converted models take a plain table of 32-bit decimal numbers (no column names).
X_test_32 = X_test.to_numpy().astype(np.float32)


# The first 100 test customers, each as a table with one row, prepared before the timing.
rows_sklearn = [X_test.iloc[[i]] for i in range(100)]
rows_onnx = [X_test_32[i:i + 1] for i in range(100)]


def median_ms(score_one, rows, repeats=1000):
    """Median time, in milliseconds, to score one customer (a different one each time)."""
    times = []
    for i in range(repeats):
        row = rows[i % len(rows)]
        start = time.perf_counter()
        score_one(row)
        times.append((time.perf_counter() - start) * 1000)
    return float(np.median(times))


models = {
    "logistic_regression": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),
    "gradient_boosting_small": HistGradientBoostingClassifier(
        learning_rate=0.1, max_iter=100, max_leaf_nodes=7, random_state=42),
}
for name, model in models.items():
    model.fit(X_train, y_train)
    # Convert. "zipmap": False asks for the probabilities as a plain table of numbers.
    onnx_model = to_onnx(model, X_test_32[:1], options={"zipmap": False})
    session = onnxruntime.InferenceSession(onnx_model.SerializeToString(),
                                           providers=["CPUExecutionProvider"])
    input_name = session.get_inputs()[0].name
    outputs = [o.name for o in session.get_outputs()]

    # Validate the converted model: do both versions give the same answers?
    p_sklearn = model.predict_proba(X_test)[:, 1]
    p_onnx = session.run(None, {input_name: X_test_32})[1][:, 1]
    changed = int(((p_sklearn >= 0.5) != (p_onnx >= 0.5)).sum())

    t_sklearn = median_ms(lambda row: model.predict_proba(row), rows_sklearn)
    t_onnx = median_ms(lambda row: session.run(None, {input_name: row}), rows_onnx)

    print(f"{name}")
    print(f"   ONNX model: {len(onnx_model.SerializeToString()):,} bytes; input '{input_name}', "
          f"outputs {outputs}")
    print(f"   largest difference in a probability: {np.abs(p_sklearn - p_onnx).max():.7f}; "
          f"changed decisions: {changed} of {len(X_test)}")
    print(f"   one customer: scikit-learn {t_sklearn:.3f} ms, ONNX Runtime {t_onnx:.3f} ms "
          f"({t_sklearn / t_onnx:.0f} times faster)")
