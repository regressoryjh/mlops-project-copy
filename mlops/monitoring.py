import os
import mlflow
import pandas as pd
import numpy as np
from sklearn.metrics import accuracy_score


def evaluate_and_log(model, X, y, run_name=None, experiment="monitoring"):
    mlflow.set_experiment(experiment)
    with mlflow.start_run(run_name=run_name):
        preds = model.predict(X)
        acc = accuracy_score(y, preds)
        mlflow.log_metric("monitored_accuracy", acc)

        # Simple drift stats
        stats = {
            "feature_mean_std": {str(i): (float(np.mean(X.iloc[:, i])), float(np.std(X.iloc[:, i])))
                                   for i in range(min(5, X.shape[1]))}
        }
        # Log as tag to keep small
        mlflow.set_tag("drift_stats_sample", str(stats))

        print(f"Monitored accuracy: {acc:.4f}")

    return acc
