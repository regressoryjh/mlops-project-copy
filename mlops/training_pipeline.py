import os
import mlflow
import mlflow.sklearn
from mlflow.models.signature import infer_signature
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import joblib


def load_data(path=None):
    if path and os.path.exists(path):
        return pd.read_csv(path)
    # fallback to sample
    sample = "data/sample_data.csv"
    if os.path.exists(sample):
        return pd.read_csv(sample)
    # synthetic
    from sklearn.datasets import make_classification
    X, y = make_classification(n_samples=200, n_features=10, n_informative=5, random_state=42)
    df = pd.DataFrame(X, columns=[f"f{i}" for i in range(X.shape[1])])
    df["target"] = y
    return df


def train(data_path=None, experiment_name="training_pipeline", run_name=None, params=None):
    df = load_data(data_path)

    if "target" not in df.columns:
        raise ValueError("Data must contain 'target' column")

    X = df.drop(columns=["target"]) 
    y = df["target"]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    params = params or {"n_estimators": 100, "random_state": 42}

    mlflow.set_experiment(experiment_name)
    # Enable autologging for sklearn
    mlflow.sklearn.autolog()

    with mlflow.start_run(run_name=run_name):
        mlflow.log_params(params)

        model = RandomForestClassifier(**params)
        model.fit(X_train, y_train)

        preds = model.predict(X_test)
        acc = accuracy_score(y_test, preds)

        mlflow.log_metric("accuracy", acc)

        # Infer signature and input example and log model with them
        try:
            input_example = X_train.head(1)
            signature = infer_signature(X_train, model.predict(X_train))
            mlflow.sklearn.log_model(model, "model", signature=signature, input_example=input_example)
        except Exception:
            # Fall back to default logging
            mlflow.sklearn.log_model(model, "model")

        # save local copy as artifact
        model_path = "models/latest_model.joblib"
        os.makedirs(os.path.dirname(model_path), exist_ok=True)
        joblib.dump(model, model_path)
        mlflow.log_artifact(model_path)

        print(f"Training finished — accuracy={acc:.4f}")

    return acc


if __name__ == "__main__":
    train()
