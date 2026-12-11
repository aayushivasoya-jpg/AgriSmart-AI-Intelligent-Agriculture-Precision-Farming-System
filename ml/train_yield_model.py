"""
Train and evaluate Crop Yield Prediction regression model (Log-Target Polynomial Ridge)
on crop_yield.csv and save the trained pipeline + metrics.
"""
import json
import os
import sys
import joblib
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ml.numpy_models import RidgeRegressorNP, TabularOneHotEncoder, YieldPredictorWrapper

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "datasets", "crop_yield.csv")
MODELS_DIR = os.path.join(BASE_DIR, "ml", "models")


def train():
    os.makedirs(MODELS_DIR, exist_ok=True)
    df = pd.read_csv(DATA_PATH).sample(frac=1, random_state=42).reset_index(drop=True)
    cat_cols = ["crop", "region", "season"]
    num_cols = ["area_hectares", "rainfall_mm", "temperature_c", "fertilizer_kg_per_ha", "pesticide_kg_per_ha"]

    split = int(0.8 * len(df))
    train_df, test_df = df.iloc[:split], df.iloc[split:]

    encoder = TabularOneHotEncoder(cat_cols, num_cols, degree2_num=True)
    X_train = encoder.fit_transform(train_df)
    y_train_log = np.log(train_df["yield_ton_per_ha"].to_numpy(dtype=np.float64))

    reg = RidgeRegressorNP(alpha=1.0).fit(X_train, y_train_log)
    wrapper = YieldPredictorWrapper(encoder, reg)

    preds = wrapper.predict(test_df)
    y_test = test_df["yield_ton_per_ha"].to_numpy(dtype=np.float64)
    ss_res = np.sum((y_test - preds) ** 2)
    ss_tot = np.sum((y_test - np.mean(y_test)) ** 2)
    r2 = float(1.0 - ss_res / ss_tot)
    mae = float(np.mean(np.abs(y_test - preds)))
    rmse = float(np.sqrt(np.mean((y_test - preds) ** 2)))

    print(f"[YieldModel] Log-Polynomial Ridge -> R2={r2:.4f}, MAE={mae:.4f}, RMSE={rmse:.4f}")

    model_path = os.path.join(MODELS_DIR, "yield_prediction_model.joblib")
    joblib.dump(wrapper, model_path)

    metrics = {
        "best_model": "Log-Polynomial Ridge Regressor",
        "r2_score": round(r2, 4),
        "mae": round(mae, 4),
        "rmse": round(rmse, 4),
        "crops": sorted(df["crop"].unique().tolist()),
        "regions": sorted(df["region"].unique().tolist()),
        "seasons": sorted(df["season"].unique().tolist()),
        "dataset_rows": len(df),
    }
    with open(os.path.join(MODELS_DIR, "yield_model_metrics.json"), "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)

    print(f"Saved yield model to {model_path}")
    return metrics


if __name__ == "__main__":
    train()
