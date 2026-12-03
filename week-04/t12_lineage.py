"""T12 demonstration: follow the lineage of the champion model back to the code and the data file.

Run in the project folder after Lab 3, with the virtual environment active:
    python t12_lineage.py
"""
import hashlib
import subprocess

import mlflow
import yaml
from mlflow import MlflowClient


def git(*args):
    """Run a Git command and return what it prints."""
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


with open("config.yaml") as f:
    config = yaml.safe_load(f)
mlflow.set_tracking_uri(config["mlflow"]["tracking_uri"])
name = config["mlflow"]["registered_model"]

# 1. From the registered model to the run that trained it.
version = MlflowClient().get_model_version_by_alias(name, "champion")
run = mlflow.get_run(version.run_id)
print(f"1. Model '{name}' version {version.version} (alias 'champion')")
print(f"   was trained in run {run.info.run_id} ({run.info.run_name}).")

# 2. From the run to the code: MLflow recorded the last Git commit at the time of the run.
commit = run.data.tags["mlflow.source.git.commit"]
message = git("log", "-1", "--format=%s", commit).strip()
files = git("ls-tree", "-r", "--name-only", commit).splitlines()
print(f"2. When the run was made, the last Git commit was {commit[:7]} ('{message}').")
print(f"   src/train.py is in that commit: {'src/train.py' in files}")

# 3. From the run to the settings: the copy of config.yaml saved with the run.
path = mlflow.artifacts.download_artifacts(run_id=run.info.run_id, artifact_path="config.yaml")
with open(path) as f:
    run_config = yaml.safe_load(f)
print(f"3. The settings saved with the run: data file '{run_config['data']['path']}',")
print(f"   excluded columns {run_config['exclude_columns']}, seed {run_config['split']['seed']}.")

# 4. From the commit to the data: the checksum recorded in data/README.md at that commit.
readme = git("show", f"{commit}:data/README.md")
recorded = [line.split(":")[1].strip() for line in readme.splitlines()
            if line.startswith("- SHA-256 checksum:")][0]
with open(run_config["data"]["path"], "rb") as f:
    actual = hashlib.sha256(f.read()).hexdigest()
print(f"4. Checksum recorded in data/README.md at that commit: {recorded[:16]}...")
print(f"   Checksum of the data file now:                     {actual[:16]}...")
print("   The data file now is the file described in data/README.md." if actual == recorded
      else "   WARNING: the data file now is not the file described in data/README.md.")

# 5. The inputs the model expects (its signature).
inputs = mlflow.models.get_model_info(f"models:/{name}@champion").signature.inputs.input_names()
print(f"5. The model expects {len(inputs)} inputs: {', '.join(inputs[:4])}, ..., {inputs[-1]}.")
print(f"   'SEX' among them: {'SEX' in inputs}")
