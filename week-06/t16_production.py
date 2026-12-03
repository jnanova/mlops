"""T16 demonstration: three candidate models seen from production.

1. Logistic regression, the champion's settings (gradient boosting with small trees) and the
   PyTorch network of Lab 2: ROC AUC, file size, training time, and scoring time.
2. Dynamic quantization of the PyTorch network: file size, scoring time, and results.
3. Where the computer time goes: one training run against many predictions.

Run in a folder that contains "default of credit card clients.xls", in the Lab 3 environment.
"""
import io
import time

import joblib
import numpy as np
import pandas as pd
import torch
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from torch import nn
from torch.ao.quantization import quantize_dynamic

torch.manual_seed(42)
torch.set_num_threads(1)

df = pd.read_excel("default of credit card clients.xls", header=1)
df = df.rename(columns={"default payment next month": "default"})
X = df.drop(columns=["ID", "SEX", "default"])     # the 22 inputs of Lab 3
y = df["default"]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42)


class DefaultNet(nn.Module):
    """The network of Lab 2: inputs -> 32 -> 16 -> 1 output (a logit)."""

    def __init__(self, n_inputs):
        super().__init__()
        self.layers = nn.Sequential(
            nn.Linear(n_inputs, 32), nn.ReLU(),
            nn.Linear(32, 16), nn.ReLU(),
            nn.Linear(16, 1),
        )

    def forward(self, x):
        return self.layers(x).squeeze(1)


class TorchModel:
    """The scaler and the network together, with a predict_proba like scikit-learn's."""

    def __init__(self, scaler, net):
        self.scaler = scaler
        self.net = net

    def predict_proba(self, rows):
        x = torch.tensor(self.scaler.transform(rows), dtype=torch.float32)
        with torch.no_grad():
            p = torch.sigmoid(self.net(x)).numpy()
        return np.column_stack([1 - p, p])


def train_torch_model():
    """Train the network as in Lab 2: 20 epochs, batches of 256, Adam, learning rate 0.001."""
    scaler = StandardScaler().fit(X_train)
    x = torch.tensor(scaler.transform(X_train), dtype=torch.float32)
    target = torch.tensor(y_train.to_numpy(), dtype=torch.float32)
    net = DefaultNet(x.shape[1])
    loss_fn = nn.BCEWithLogitsLoss()
    optimizer = torch.optim.Adam(net.parameters(), lr=0.001)
    generator = torch.Generator().manual_seed(42)
    for epoch in range(20):
        net.train()
        order = torch.randperm(len(x), generator=generator)
        for i in range(0, len(order), 256):
            batch = order[i:i + 256]
            optimizer.zero_grad()
            loss_fn(net(x[batch]), target[batch]).backward()
            optimizer.step()
    net.eval()
    return TorchModel(scaler, net)


def size_kb(model):
    """Size of the saved model in kilobytes (PyTorch: state dictionary + scaler, as in Lab 2)."""
    buffer = io.BytesIO()
    if isinstance(model, TorchModel):
        torch.save(model.net.state_dict(), buffer)
        joblib.dump(model.scaler, buffer)
    else:
        joblib.dump(model, buffer)
    return buffer.getbuffer().nbytes / 1000


def one_customer_times_ms(model, repeats=1000):
    """Score one customer at a time, as the web service does; return the times in milliseconds."""
    times = []
    for i in range(repeats):
        row = X_test.iloc[[i % 100]]                     # a table with one row
        start = time.perf_counter()
        model.predict_proba(row)
        times.append((time.perf_counter() - start) * 1000)
    return np.array(times)


def batch_time_ms(model):
    """Score all 6,000 test customers at once (the best of 5 tries), in milliseconds."""
    best = float("inf")
    for _ in range(5):
        start = time.perf_counter()
        model.predict_proba(X_test)
        best = min(best, time.perf_counter() - start)
    return best * 1000


candidates = {
    "logistic_regression": lambda: make_pipeline(
        StandardScaler(), LogisticRegression(max_iter=1000)).fit(X_train, y_train),
    "gradient_boosting_small": lambda: HistGradientBoostingClassifier(
        learning_rate=0.1, max_iter=100, max_leaf_nodes=7, random_state=42).fit(X_train, y_train),
    "pytorch_mlp": train_torch_model,
}

print("1. Three candidate models (your times will be different; compare the order)")
print("                              ROC    size  training   one customer (ms)  6,000 at once")
print("   model                      AUC      kB   seconds   median  95th pct.          (ms)")
models, train_seconds = {}, {}
for name, train in candidates.items():
    start = time.perf_counter()
    models[name] = train()
    train_seconds[name] = time.perf_counter() - start
    auc = roc_auc_score(y_test, models[name].predict_proba(X_test)[:, 1])
    one = one_customer_times_ms(models[name])
    print(f"   {name:24s} {auc:5.3f} {size_kb(models[name]):7.1f} {train_seconds[name]:9.2f} "
          f"{np.median(one):8.3f} {np.percentile(one, 95):10.3f} "
          f"{batch_time_ms(models[name]):13.1f}")

print("\n2. Dynamic quantization of the PyTorch network (weights stored as 8-bit whole numbers)")
original = models["pytorch_mlp"]
quantized = TorchModel(original.scaler,
                       quantize_dynamic(original.net, {nn.Linear}, dtype=torch.qint8))
for label, model in [("original: ", original), ("quantized:", quantized)]:
    print(f"   {label} size {size_kb(model):.1f} kB, "
          f"one customer: median {np.median(one_customer_times_ms(model)):.3f} ms")
p_original = original.predict_proba(X_test)[:, 1]
p_one_at_a_time = np.array(
    [quantized.predict_proba(X_test.iloc[[i]])[0, 1] for i in range(len(X_test))])
p_all_at_once = quantized.predict_proba(X_test)[:, 1]
print(f"   {'':36s} ROC AUC   changed decisions   largest change")
print(f"   {'original (any way of scoring)':36s} {roc_auc_score(y_test, p_original):7.3f}")
for label, p in [("quantized, one customer at a time", p_one_at_a_time),
                 ("quantized, 6,000 customers at once", p_all_at_once)]:
    changed = int(((p_original >= 0.5) != (p >= 0.5)).sum())
    print(f"   {label:36s} {roc_auc_score(y_test, p):7.3f} {changed:19d} "
          f"{np.abs(p_original - p).max():16.3f}")
# The most extreme input value in the test set, after standardisation.
z = pd.DataFrame(original.scaler.transform(X_test), columns=X.columns)
position, column = z.abs().stack().idxmax()
print(f"   most extreme test value: test customer {position + 1}, "
      f"{column} = {X_test.iloc[position][column]:,}")
print(f"   ({z.iloc[position][column]:.1f} standard deviations above the training mean)")

print("\n3. Where the computer time goes (champion's settings)")
champion = models["gradient_boosting_small"]
seconds = train_seconds["gradient_boosting_small"]
one_ms = np.median(one_customer_times_ms(champion))
in_batch_ms = batch_time_ms(champion) / len(X_test)
print(f"   one training run:                   {seconds:.2f} s")
print(f"   one customer alone:                 {one_ms:.3f} ms")
print(f"   one customer in a batch of 6,000:   {in_batch_ms:.4f} ms")
print(f"   predictions that take as long as one training run: "
      f"{seconds * 1000 / one_ms:,.0f} one at a time, "
      f"{seconds * 1000 / in_batch_ms:,.0f} in batches")
