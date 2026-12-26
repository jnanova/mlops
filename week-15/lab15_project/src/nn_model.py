"""Lab 2: a small neural network in PyTorch, trained on the same split as the other models."""
import time
from pathlib import Path

import joblib
import pandas as pd
import torch
from sklearn.preprocessing import StandardScaler
from torch import nn

from data import SEED, load_data, split_data
from metrics import compute_metrics

MODELS_DIR = Path("models")
RESULTS_FILE = Path("reports/pytorch_results.csv")

EPOCHS = 20
BATCH_SIZE = 256
LEARNING_RATE = 0.001


class DefaultNet(nn.Module):
    """23 inputs -> 32 -> 16 -> 1 output (a logit: the log-odds of default)."""

    def __init__(self, n_inputs):
        super().__init__()
        self.layers = nn.Sequential(
            nn.Linear(n_inputs, 32),
            nn.ReLU(),
            nn.Linear(32, 16),
            nn.ReLU(),
            nn.Linear(16, 1),
        )

    def forward(self, x):
        return self.layers(x).squeeze(1)


def main():
    # Make the results repeatable.
    torch.manual_seed(SEED)
    torch.set_num_threads(1)

    X_train, X_test, y_train, y_test = split_data(load_data())

    # Neural networks train badly on inputs with very different scales,
    # so we standardise each column using the training data only.
    scaler = StandardScaler().fit(X_train)
    X_train_t = torch.tensor(scaler.transform(X_train), dtype=torch.float32)
    X_test_t = torch.tensor(scaler.transform(X_test), dtype=torch.float32)
    y_train_t = torch.tensor(y_train.to_numpy(), dtype=torch.float32)

    model = DefaultNet(X_train_t.shape[1])
    loss_fn = nn.BCEWithLogitsLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=LEARNING_RATE)
    generator = torch.Generator().manual_seed(SEED)

    start = time.perf_counter()
    for epoch in range(1, EPOCHS + 1):
        model.train()
        order = torch.randperm(len(X_train_t), generator=generator)
        total_loss = 0.0
        for i in range(0, len(order), BATCH_SIZE):
            batch = order[i:i + BATCH_SIZE]
            optimizer.zero_grad()
            loss = loss_fn(model(X_train_t[batch]), y_train_t[batch])
            loss.backward()
            optimizer.step()
            total_loss += loss.item() * len(batch)
        if epoch % 5 == 0:
            print(f"Epoch {epoch:2d}: average training loss {total_loss / len(order):.4f}")
    train_seconds = time.perf_counter() - start

    model.eval()
    with torch.no_grad():
        y_prob = torch.sigmoid(model(X_test_t)).numpy()

    MODELS_DIR.mkdir(exist_ok=True)
    torch.save(model.state_dict(), MODELS_DIR / "pytorch_mlp.pt")
    joblib.dump(scaler, MODELS_DIR / "pytorch_mlp_scaler.joblib")
    print("Trained and saved: pytorch_mlp")

    row = {"model": "pytorch_mlp"}
    row.update(compute_metrics(y_test, y_prob))
    row["train_seconds"] = train_seconds
    results = pd.DataFrame([row]).set_index("model").round(3)
    RESULTS_FILE.parent.mkdir(exist_ok=True)
    results.to_csv(RESULTS_FILE)
    print()
    print(results.to_string())


if __name__ == "__main__":
    main()
