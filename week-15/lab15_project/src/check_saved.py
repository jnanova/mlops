"""Lab 2: load every saved model from its file and check that it gives the same ROC AUC."""
from pathlib import Path

import joblib
import pandas as pd
import torch

from data import load_data, split_data
from metrics import compute_metrics
from nn_model import DefaultNet

MODELS_DIR = Path("models")
RESULTS_FILES = [Path("reports/zoo_results.csv"), Path("reports/pytorch_results.csv")]


def main():
    X_train, X_test, y_train, y_test = split_data(load_data())
    saved_results = pd.concat([pd.read_csv(f, index_col="model") for f in RESULTS_FILES])

    for name in saved_results.index:
        if name == "pytorch_mlp":
            scaler = joblib.load(MODELS_DIR / "pytorch_mlp_scaler.joblib")
            model = DefaultNet(X_test.shape[1])
            model.load_state_dict(torch.load(MODELS_DIR / "pytorch_mlp.pt", weights_only=True))
            model.eval()
            X_test_t = torch.tensor(scaler.transform(X_test), dtype=torch.float32)
            with torch.no_grad():
                y_prob = torch.sigmoid(model(X_test_t)).numpy()
        else:
            model = joblib.load(MODELS_DIR / f"{name}.joblib")
            y_prob = model.predict_proba(X_test)[:, 1]

        auc_now = round(compute_metrics(y_test, y_prob)["roc_auc"], 3)
        auc_saved = saved_results.loc[name, "roc_auc"]
        status = "OK" if auc_now == auc_saved else "DIFFERENT"
        print(f"{name:20s} saved {auc_saved:.3f}  reloaded {auc_now:.3f}  {status}")


if __name__ == "__main__":
    main()
