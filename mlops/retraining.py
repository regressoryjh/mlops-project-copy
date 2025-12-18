import os
import mlflow
import mlflow.sklearn
from mlflow.models.signature import infer_signature
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, f1_score
import joblib
import tempfile


def load_data(path=None):
    # Try common data paths
    candidates = [path] if path else []
    candidates += [
        "data/processed.csv",
        "data/processed_data.csv",
    ]

    for p in candidates:
        if p and os.path.exists(p):
            return pd.read_csv(p)

    # Fallback: synthetic dataset
    from sklearn.datasets import make_classification
    X, y = make_classification(n_samples=200, n_features=10, n_informative=5, random_state=42)
    df = pd.DataFrame(X, columns=[f"f{i}" for i in range(X.shape[1])])
    df["target"] = y
    return df


def train_and_log(data_path=None, experiment_name="retraining", run_name=None):
    df = load_data(data_path)

    if "target" not in df.columns:
        raise ValueError("No 'target' column found in data")

    X = df.drop(columns=["target"]) 
    y = df["target"]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Simple hyperparameters
    params = {"n_estimators": 100, "max_depth": None, "random_state": 42}

    mlflow.set_experiment(experiment_name)
    # Enable sklearn autologging
    mlflow.sklearn.autolog()

    with mlflow.start_run(run_name=run_name):
        mlflow.log_params(params)

        model = RandomForestClassifier(**params)
        model.fit(X_train, y_train)

        preds = model.predict(X_test)
        acc = accuracy_score(y_test, preds)
        f1 = f1_score(y_test, preds, average="weighted")

        mlflow.log_metric("accuracy", acc)
        mlflow.log_metric("f1_weighted", f1)

        # Save model locally and log as artifact with signature
        tmpdir = tempfile.mkdtemp()
        model_path = os.path.join(tmpdir, "model.joblib")
        joblib.dump(model, model_path)
        try:
            input_example = X_train.head(1)
            signature = infer_signature(X_train, model.predict(X_train))
            mlflow.sklearn.log_model(model, "model", signature=signature, input_example=input_example)
        except Exception:
            mlflow.sklearn.log_model(model, "model")

        mlflow.log_artifact(model_path, artifact_path="model_files")

        print(f"Logged run — accuracy={acc:.4f}, f1={f1:.4f}")

    return acc, f1


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--data", help="Path to CSV data file", default=None)
    parser.add_argument("--experiment", help="MLflow experiment name", default="retraining")
    args = parser.parse_args()

    train_and_log(data_path=args.data, experiment_name=args.experiment)
