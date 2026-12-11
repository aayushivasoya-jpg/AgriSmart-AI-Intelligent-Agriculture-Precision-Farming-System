"""
Train and evaluate Crop Recommendation ML models (GaussianNB vs NeuralNet MLP)
on crop_recommendation.csv and save the best model + metrics.
"""
import json
import os
import sys
import joblib
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ml.numpy_models import GaussianNBClassifier, NeuralNetClassifier

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "datasets", "crop_recommendation.csv")
MODELS_DIR = os.path.join(BASE_DIR, "ml", "models")


def train():
    os.makedirs(MODELS_DIR, exist_ok=True)
    df = pd.read_csv(DATA_PATH).sample(frac=1, random_state=42).reset_index(drop=True)
    features = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]
    X = df[features].to_numpy(dtype=np.float64)
    y = df["label"].to_numpy()

    split = int(0.8 * len(df))
    X_train, X_test = X[:split], X[split:]
    y_train, y_test = y[:split], y[split:]

    candidates = {
        "GaussianNaiveBayes": GaussianNBClassifier(),
        "NeuralNetMLP": NeuralNetClassifier(hidden_dim=64, lr=0.015, epochs=400, seed=42),
    }

    best_name, best_model, best_acc = None, None, -1.0
    scores = {}
    for name, model in candidates.items():
        model.fit(X_train, y_train)
        preds = model.predict(X_test)
        acc = float(np.mean(preds == y_test))
        scores[name] = round(acc, 4)
        print(f"[CropModel] {name} Test Accuracy: {acc:.4f}")
        if acc > best_acc:
            best_name, best_model, best_acc = name, model, acc

    model_path = os.path.join(MODELS_DIR, "crop_recommendation_model.joblib")
    joblib.dump({"model": best_model, "features": features}, model_path)

    metrics = {
        "best_model": best_name,
        "accuracy": round(best_acc, 4),
        "all_models": scores,
        "features": features,
        "classes": sorted(df["label"].unique().tolist()),
        "dataset_rows": len(df),
    }
    with open(os.path.join(MODELS_DIR, "crop_model_metrics.json"), "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)

    print(f"Saved best crop model ({best_name}, acc={best_acc:.4f}) to {model_path}")
    return metrics


if __name__ == "__main__":
    train()
