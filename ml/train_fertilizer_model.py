"""
Train and evaluate Fertilizer Recommendation Neural Network on fertilizer_recommendation.csv.
"""
import json
import os
import sys
import joblib
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ml.numpy_models import FertilizerPredictorWrapper, NeuralNetClassifier, TabularOneHotEncoder

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "datasets", "fertilizer_recommendation.csv")
MODELS_DIR = os.path.join(BASE_DIR, "ml", "models")


def train():
    os.makedirs(MODELS_DIR, exist_ok=True)
    df = pd.read_csv(DATA_PATH).sample(frac=1, random_state=42).reset_index(drop=True)
    cat_cols = []
    num_cols = ["N", "P", "K", "ph", "moisture"]

    split = int(0.8 * len(df))
    train_df, test_df = df.iloc[:split], df.iloc[split:]

    encoder = TabularOneHotEncoder(cat_cols, num_cols, degree2_num=False)
    X_train = encoder.fit_transform(train_df)
    y_train = train_df["fertilizer"].to_numpy()

    clf = NeuralNetClassifier(hidden_dim=64, lr=0.02, epochs=600, l2=1e-5, seed=42).fit(X_train, y_train)
    wrapper = FertilizerPredictorWrapper(encoder, clf)

    preds = wrapper.predict(test_df)
    y_test = test_df["fertilizer"].to_numpy()
    acc = float(np.mean(preds == y_test))
    print(f"[FertilizerModel] NeuralNetMLP Test Accuracy: {acc:.4f}")

    model_path = os.path.join(MODELS_DIR, "fertilizer_model.joblib")
    joblib.dump(wrapper, model_path)

    metrics = {
        "best_model": "NeuralNetMLP (2-Layer ReLU+Softmax)",
        "accuracy": round(acc, 4),
        "classes": sorted(df["fertilizer"].unique().tolist()),
        "crops": sorted(df["crop"].unique().tolist()),
        "soil_types": sorted(df["soil_type"].unique().tolist()),
        "dataset_rows": len(df),
    }
    with open(os.path.join(MODELS_DIR, "fertilizer_model_metrics.json"), "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)

    print(f"Saved fertilizer model to {model_path}")
    return metrics


if __name__ == "__main__":
    train()
