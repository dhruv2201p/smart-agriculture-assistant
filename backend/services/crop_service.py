"""
Crop Recommendation Service
===========================
Loads the trained CatBoost classifier (`crop_model.pkl`) lazily on the first
request and predicts the best crop from 7 soil & climate features.
"""

import pickle
import threading
import numpy as np

from backend.config import (
    CROP_MODEL_PATH,
    CROP_SCALER_MEAN,
    CROP_SCALER_SCALE,
)

_crop_lock = threading.Lock()
_crop_model = None
_MEAN_ARRAY = np.array(CROP_SCALER_MEAN, dtype=np.float64)
_SCALE_ARRAY = np.array(CROP_SCALER_SCALE, dtype=np.float64)


def _load_crop_model():
    """Load the CatBoost model once and keep it cached in memory."""
    global _crop_model
    if _crop_model is not None:
        return _crop_model

    with _crop_lock:
        if _crop_model is None:
            with open(CROP_MODEL_PATH, "rb") as f:
                _crop_model = pickle.load(f)
    return _crop_model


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
    Scale the 7 soil/weather readings using the training StandardScaler values
    and return the recommended crop name plus confidence percentage.
    """
    model = _load_crop_model()

    # Keep the exact feature order used during training: [N, P, K, temperature, humidity, ph, rainfall]
    raw_features = np.array(
        [[nitrogen, phosphorus, potassium, temperature, humidity, ph, rainfall]],
        dtype=np.float64,
    )

    # StandardScaler formula: z = (x - mean) / std
    scaled_features = (raw_features - _MEAN_ARRAY) / _SCALE_ARRAY

    prediction = model.predict(scaled_features)
    crop_name = str(np.asarray(prediction).ravel()[0])

    confidence = 0.0
    if hasattr(model, "predict_proba"):
        probabilities = model.predict_proba(scaled_features)
        confidence = float(np.max(probabilities)) * 100.0

    return {
        "recommended_crop": crop_name,
        "confidence": round(confidence, 2),
    }
