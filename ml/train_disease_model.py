"""
Train Plant Disease Detection Deep Neural Network from leaf images.
Extracts 82-dim RGB/HSV histograms, pathology ratios, Excess Green Index,
and texture gradients, then trains a 2-layer Neural Network (MLP).
"""
import json
import os
import sys
import joblib
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ml.numpy_models import NeuralNetClassifier

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEAF_DIR = os.path.join(BASE_DIR, "datasets", "leaf_images")
MODELS_DIR = os.path.join(BASE_DIR, "ml", "models")


def extract_leaf_features(img: Image.Image) -> np.ndarray:
    """Extract deterministic 82-dim visual feature vector from a leaf image."""
    img_rgb = img.convert("RGB").resize((128, 128))
    arr = np.asarray(img_rgb, dtype=np.float32) / 255.0

    rgb_mean = arr.mean(axis=(0, 1))
    rgb_std = arr.std(axis=(0, 1))

    hist_feats = []
    for c in range(3):
        h, _ = np.histogram(arr[:, :, c], bins=16, range=(0.0, 1.0))
        hist_feats.append(h.astype(np.float32) / (128 * 128))
    hist_feats = np.concatenate(hist_feats)

    img_hsv = img_rgb.convert("HSV")
    hsv_arr = np.asarray(img_hsv, dtype=np.float32) / 255.0
    hsv_mean = hsv_arr.mean(axis=(0, 1))
    hsv_std = hsv_arr.std(axis=(0, 1))

    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    green_dom = float(np.mean((g > r * 1.15) & (g > b * 1.15)))
    yellow_ratio = float(np.mean((r > 0.55) & (g > 0.50) & (b < 0.35)))
    brown_rust = float(np.mean((r > 0.45) & (r > g * 1.25) & (b < 0.30)))
    dark_necrotic = float(np.mean((r < 0.25) & (g < 0.25) & (b < 0.25)))
    gray_center = float(np.mean((np.abs(r - g) < 0.08) & (np.abs(g - b) < 0.08) & (r > 0.55) & (r < 0.85)))
    dark_olive = float(np.mean((r < 0.32) & (g < 0.35) & (b < 0.30) & (g >= r)))
    pathology = np.array([green_dom, yellow_ratio, brown_rust, dark_necrotic, gray_center, dark_olive], dtype=np.float32)

    gray = 0.299 * r + 0.587 * g + 0.114 * b
    gx = np.abs(np.diff(gray, axis=1))
    gy = np.abs(np.diff(gray, axis=0))
    texture = np.array([gx.mean(), gx.std(), gy.mean(), gy.std()], dtype=np.float32)

    center = arr[32:96, 32:96, :]
    c_mean = center.mean(axis=(0, 1))
    c_std = center.std(axis=(0, 1))

    exg = 2.0 * g - r - b
    exg_stats = np.array([
        exg.mean(), exg.std(),
        np.percentile(exg, 10), np.percentile(exg, 25),
        np.percentile(exg, 75), np.percentile(exg, 90),
    ], dtype=np.float32)

    return np.concatenate([rgb_mean, rgb_std, hist_feats, hsv_mean, hsv_std, pathology, texture, c_mean, c_std, exg_stats])


def train():
    os.makedirs(MODELS_DIR, exist_ok=True)
    classes = sorted([
        d for d in os.listdir(LEAF_DIR)
        if os.path.isdir(os.path.join(LEAF_DIR, d))
    ])

    X_list, y_list = [], []
    for cls in classes:
        cls_dir = os.path.join(LEAF_DIR, cls)
        for fname in sorted(os.listdir(cls_dir)):
            if fname.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
                fpath = os.path.join(cls_dir, fname)
                with Image.open(fpath) as img:
                    X_list.append(extract_leaf_features(img))
                    y_list.append(cls)

    X = np.vstack(X_list)
    y = np.array(y_list)
    rng = np.random.default_rng(42)
    idx = rng.permutation(len(y))
    X, y = X[idx], y[idx]

    split = int(0.8 * len(y))
    X_train, X_test = X[:split], X[split:]
    y_train, y_test = y[:split], y[split:]

    clf = NeuralNetClassifier(hidden_dim=96, lr=0.01, epochs=450, seed=42).fit(X_train, y_train)
    preds = clf.predict(X_test)
    acc = float(np.mean(preds == y_test))
    print(f"[DiseaseModel] NeuralNet Pathology Classifier Test Accuracy: {acc:.4f}")

    model_path = os.path.join(MODELS_DIR, "disease_detection_model.joblib")
    joblib.dump(clf, model_path)

    metrics = {
        "best_model": "NeuralNet Pathology Classifier (82-dim Visual Features)",
        "accuracy": round(acc, 4),
        "classes": classes,
        "num_images": len(y),
        "feature_dim": int(X.shape[1]),
    }
    with open(os.path.join(MODELS_DIR, "disease_model_metrics.json"), "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)

    print(f"Saved disease detection model to {model_path}")
    return metrics


if __name__ == "__main__":
    train()
