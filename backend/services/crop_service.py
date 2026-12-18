"""
Crop Recommendation Service
===========================
Predicts the optimal crop from 7 soil & weather readings using the trained
CatBoost classifier's 1,000 oblivious decision trees exported to `crop_trees.npz`.

Why `crop_trees.npz` instead of loading `crop_model.pkl` with `catboost`?
Installing `catboost` on Vercel also pulls in `matplotlib`, `scipy`, `pandas`,
`plotly`, and `graphviz`, pushing the Python serverless bundle to 703.70 MB
(above Vercel's 500 MB limit). Exporting the trained symmetric trees into a
1.95 MB compressed NumPy archive gives identical predictions using only NumPy.
"""

import threading
import numpy as np

from backend.config import (
    CROP_MODEL_PATH,
    CROP_SCALER_MEAN,
    CROP_SCALER_SCALE,
)

_crop_lock = threading.Lock()
_crop_trees = None
_MEAN_ARRAY = np.array(CROP_SCALER_MEAN, dtype=np.float64)
_SCALE_ARRAY = np.array(CROP_SCALER_SCALE, dtype=np.float64)


def _load_crop_trees():
    """Load the exported CatBoost tree arrays once and cache them in memory."""
    global _crop_trees
    if _crop_trees is not None:
        return _crop_trees

    with _crop_lock:
        if _crop_trees is None:
            data = np.load(CROP_MODEL_PATH, allow_pickle=False)
            _crop_trees = {
                "feat_idx": data["feat_idx"],      # shape: (1000, 6)
                "borders": data["borders"],        # shape: (1000, 6)
                "leaf_vals": data["leaf_vals"],    # shape: (1000, 64, 22)
                "classes": data["classes"],        # shape: (22,)
            }
    return _crop_trees


def predict_crop(
    nitrogen: float,
    phosphorus: float,
    potassium: float,
    temperature: float,
    humidity: float,
    ph: float,
    rainfall: float,
) -> dict:
    """
    Scale the 7 soil/weather inputs with the training StandardScaler constants
    and evaluate the 1,000 oblivious CatBoost trees to return crop + confidence.
    """
    trees = _load_crop_trees()

    # Exact feature order from training: [N, P, K, temperature, humidity, ph, rainfall]
    raw_features = np.array(
        [nitrogen, phosphorus, potassium, temperature, humidity, ph, rainfall],
        dtype=np.float64,
    )
    scaled = ((raw_features - _MEAN_ARRAY) / _SCALE_ARRAY).astype(np.float32)

    # Evaluate all 1,000 symmetric (depth-6) trees at once:
    # Each split checks (scaled[feature] > border), forming a 6-bit leaf index (0..63).
    bits = (scaled[trees["feat_idx"]] > trees["borders"]).astype(np.int32)
    leaf_idx = (bits * (1 << np.arange(bits.shape[1]))).sum(axis=1)

    # Sum leaf logits across all trees, then apply numerically stable softmax
    n_trees = trees["leaf_vals"].shape[0]
    logits = trees["leaf_vals"][np.arange(n_trees), leaf_idx].sum(axis=0)
    logits = logits - np.max(logits)
    probabilities = np.exp(logits) / np.sum(np.exp(logits))

    best_idx = int(np.argmax(probabilities))
    crop_name = str(trees["classes"][best_idx])
    confidence = float(probabilities[best_idx]) * 100.0

    return {
        "recommended_crop": crop_name,
        "confidence": round(confidence, 2),
    }
