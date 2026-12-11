"""
Pure-NumPy Machine Learning & Neural Network implementations for AgriSmart AI.
Trains on real CSV/image datasets without requiring blocked Cython DLLs.
"""
import numpy as np


class StandardScalerNP:
    def fit(self, X: np.ndarray) -> "StandardScalerNP":
        self.mean_ = np.mean(X, axis=0)
        self.scale_ = np.std(X, axis=0)
        self.scale_[self.scale_ < 1e-8] = 1.0
        return self

    def transform(self, X: np.ndarray) -> np.ndarray:
        return (X - self.mean_) / self.scale_

    def fit_transform(self, X: np.ndarray) -> np.ndarray:
        return self.fit(X).transform(X)


class GaussianNBClassifier:
    """Multi-class Gaussian Naive Bayes with calibrated probability outputs."""

    def fit(self, X: np.ndarray, y: np.ndarray) -> "GaussianNBClassifier":
        self.classes_ = np.unique(y)
        n_classes = len(self.classes_)
        n_features = X.shape[1]
        self.means_ = np.zeros((n_classes, n_features), dtype=np.float64)
        self.vars_ = np.zeros((n_classes, n_features), dtype=np.float64)
        self.priors_ = np.zeros(n_classes, dtype=np.float64)

        for idx, c in enumerate(self.classes_):
            Xc = X[y == c]
            self.means_[idx] = Xc.mean(axis=0)
            self.vars_[idx] = Xc.var(axis=0) + 1e-4
            self.priors_[idx] = len(Xc) / len(X)
        return self

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        log_probs = []
        for idx in range(len(self.classes_)):
            mean = self.means_[idx]
            var = self.vars_[idx]
            prior = np.log(self.priors_[idx] + 1e-12)
            ll = -0.5 * np.sum(np.log(2.0 * np.pi * var) + ((X - mean) ** 2) / var, axis=1)
            log_probs.append(prior + ll)
        lp = np.vstack(log_probs).T
        lp -= np.max(lp, axis=1, keepdims=True)
        probs = np.exp(lp)
        probs /= np.sum(probs, axis=1, keepdims=True)
        return probs

    def predict(self, X: np.ndarray) -> np.ndarray:
        probs = self.predict_proba(X)
        return self.classes_[np.argmax(probs, axis=1)]


class NeuralNetClassifier:
    """2-layer MLP Neural Network (Input -> ReLU -> Softmax) trained with Adam."""

    def __init__(self, hidden_dim: int = 64, lr: float = 0.01, epochs: int = 350, l2: float = 1e-4, seed: int = 42):
        self.hidden_dim = hidden_dim
        self.lr = lr
        self.epochs = epochs
        self.l2 = l2
        self.seed = seed
        self.scaler = StandardScalerNP()

    def fit(self, X: np.ndarray, y: np.ndarray) -> "NeuralNetClassifier":
        rng = np.random.default_rng(self.seed)
        Xs = self.scaler.fit_transform(X.astype(np.float64))
        self.classes_ = np.unique(y)
        class_to_idx = {c: i for i, c in enumerate(self.classes_)}
        y_idx = np.array([class_to_idx[c] for c in y])
        n_samples, n_features = Xs.shape
        n_classes = len(self.classes_)

        Y_onehot = np.zeros((n_samples, n_classes), dtype=np.float64)
        Y_onehot[np.arange(n_samples), y_idx] = 1.0

        self.W1 = rng.normal(0, np.sqrt(2.0 / n_features), size=(n_features, self.hidden_dim))
        self.b1 = np.zeros((1, self.hidden_dim), dtype=np.float64)
        self.W2 = rng.normal(0, np.sqrt(2.0 / self.hidden_dim), size=(self.hidden_dim, n_classes))
        self.b2 = np.zeros((1, n_classes), dtype=np.float64)

        params = [self.W1, self.b1, self.W2, self.b2]
        m = [np.zeros_like(p) for p in params]
        v = [np.zeros_like(p) for p in params]
        beta1, beta2, eps = 0.9, 0.999, 1e-8

        for t in range(1, self.epochs + 1):
            Z1 = Xs @ self.W1 + self.b1
            A1 = np.maximum(0.0, Z1)
            Z2 = A1 @ self.W2 + self.b2
            Z2 -= np.max(Z2, axis=1, keepdims=True)
            exp_Z2 = np.exp(Z2)
            probs = exp_Z2 / np.sum(exp_Z2, axis=1, keepdims=True)

            dZ2 = (probs - Y_onehot) / n_samples
            dW2 = A1.T @ dZ2 + self.l2 * self.W2
            db2 = np.sum(dZ2, axis=0, keepdims=True)
            dA1 = dZ2 @ self.W2.T
            dZ1 = dA1 * (Z1 > 0)
            dW1 = Xs.T @ dZ1 + self.l2 * self.W1
            db1 = np.sum(dZ1, axis=0, keepdims=True)

            grads = [dW1, db1, dW2, db2]
            for i, (p, g) in enumerate(zip(params, grads)):
                m[i] = beta1 * m[i] + (1 - beta1) * g
                v[i] = beta2 * v[i] + (1 - beta2) * (g ** 2)
                m_hat = m[i] / (1 - beta1 ** t)
                v_hat = v[i] / (1 - beta2 ** t)
                p -= self.lr * m_hat / (np.sqrt(v_hat) + eps)

        return self

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        Xs = self.scaler.transform(X.astype(np.float64))
        A1 = np.maximum(0.0, Xs @ self.W1 + self.b1)
        Z2 = A1 @ self.W2 + self.b2
        Z2 -= np.max(Z2, axis=1, keepdims=True)
        exp_Z2 = np.exp(Z2)
        return exp_Z2 / np.sum(exp_Z2, axis=1, keepdims=True)

    def predict(self, X: np.ndarray) -> np.ndarray:
        return self.classes_[np.argmax(self.predict_proba(X), axis=1)]


class TabularOneHotEncoder:
    """Encodes categorical columns + numeric columns + optional quadratic terms."""

    def __init__(self, cat_cols: list[str], num_cols: list[str], degree2_num: bool = False):
        self.cat_cols = cat_cols
        self.num_cols = num_cols
        self.degree2_num = degree2_num
        self.categories_ = {}
        self.scaler = StandardScalerNP()

    def fit(self, df) -> "TabularOneHotEncoder":
        for c in self.cat_cols:
            self.categories_[c] = sorted(df[c].astype(str).unique().tolist())
        num_arr = df[self.num_cols].to_numpy(dtype=np.float64)
        self.scaler.fit(num_arr)
        return self

    def transform(self, df) -> np.ndarray:
        parts = []
        for c in self.cat_cols:
            cats = self.categories_[c]
            col_vals = df[c].astype(str).tolist()
            mat = np.zeros((len(col_vals), len(cats)), dtype=np.float64)
            cat_idx = {k: i for i, k in enumerate(cats)}
            for r, val in enumerate(col_vals):
                if val in cat_idx:
                    mat[r, cat_idx[val]] = 1.0
            parts.append(mat)
        num_scaled = self.scaler.transform(df[self.num_cols].to_numpy(dtype=np.float64))
        parts.append(num_scaled)
        if self.degree2_num:
            parts.append(num_scaled ** 2)
        return np.hstack(parts)

    def fit_transform(self, df) -> np.ndarray:
        return self.fit(df).transform(df)


class RidgeRegressorNP:
    """Closed-form Ridge Regression with crop-aware interaction support."""

    def __init__(self, alpha: float = 1.0):
        self.alpha = alpha

    def fit(self, X: np.ndarray, y: np.ndarray) -> "RidgeRegressorNP":
        Xb = np.hstack([np.ones((X.shape[0], 1)), X])
        I = np.eye(Xb.shape[1])
        I[0, 0] = 0.0
        self.coef_ = np.linalg.solve(Xb.T @ Xb + self.alpha * I, Xb.T @ y)
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        Xb = np.hstack([np.ones((X.shape[0], 1)), X])
        return Xb @ self.coef_


class YieldPredictorWrapper:
    def __init__(self, encoder: TabularOneHotEncoder, regressor: RidgeRegressorNP):
        self.encoder = encoder
        self.regressor = regressor

    def predict(self, df) -> np.ndarray:
        X = self.encoder.transform(df)
        log_pred = self.regressor.predict(X)
        return np.clip(np.exp(log_pred), 0.2, 200.0)


class FertilizerPredictorWrapper:
    def __init__(self, encoder: TabularOneHotEncoder, clf: NeuralNetClassifier):
        self.encoder = encoder
        self.clf = clf

    def predict(self, df) -> np.ndarray:
        X = self.encoder.transform(df)
        return self.clf.predict(X)

