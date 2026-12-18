"""
Lazy TFLite Model Loader & /tmp Cache
=====================================

Why this file exists (in simple words):
1. Vercel Serverless Functions have a size limit and cannot bundle all 13 disease
   models (~23 MB each = ~300 MB total) or full TensorFlow (>400 MB).
2. So we store the 13 lightweight `.tflite` models externally on Hugging Face
   and use `ai-edge-litert` (~20 MB) to run inference instead of full TensorFlow.
3. We NEVER load models when Python imports this file. Instead, we load lazily:
   - The first time a user requests a crop (say "apple"), we check if
     `apple_resnet50.tflite` is already in `/tmp/models` (or locally on disk).
   - If not, we download it from `MODEL_REPO_URL` into `/tmp/models` (the only
     writable folder on Vercel serverless containers).
   - Then we create a TFLite Interpreter and save it in `_INTERPRETER_CACHE`
     (a Python dict) so later requests for the same crop reuse it instantly.
"""

import logging
import os
import threading
import urllib.request
from typing import Any, Dict

from backend.config import (
    DISEASE_CROPS,
    GATEKEEPER_MODEL_FILE,
    LOCAL_DISEASE_MODELS_DIR,
    MODEL_REPO_URL,
    TMP_MODELS_DIR,
)

logger = logging.getLogger("model_loader")

# Thread lock prevents two simultaneous requests from downloading the same file twice.
_cache_lock = threading.Lock()

# Dictionary caching loaded TFLite interpreters by crop key, e.g. {"apple": Interpreter}
_INTERPRETER_CACHE: Dict[str, Any] = {}


def _get_interpreter_class():
    """
    Import LiteRT Interpreter lazily so server startup stays fast.
    Uses `ai-edge-litert` in production on Vercel; falls back to TensorFlow Lite
    only if TensorFlow is installed in a local developer environment.
    """
    try:
        from ai_edge_litert.interpreter import Interpreter
        return Interpreter
    except ImportError:
        import tensorflow as tf
        return tf.lite.Interpreter


def _download_tflite_model(filename: str, destination_path: str) -> str:
    """Download a single .tflite file from MODEL_REPO_URL into /tmp/models."""
    if not MODEL_REPO_URL:
        raise FileNotFoundError(
            f"Model '{filename}' is not on disk and MODEL_REPO_URL is not configured."
        )

    os.makedirs(os.path.dirname(destination_path), exist_ok=True)
    url = f"{MODEL_REPO_URL}/{filename}"
    temp_path = f"{destination_path}.download"

    logger.info(f"Downloading TFLite model from {url} ...")
    req = urllib.request.Request(url, headers={"User-Agent": "SmartAgricultureAssistant/1.0"})

    try:
        with urllib.request.urlopen(req, timeout=45) as response, open(temp_path, "wb") as out:
            while True:
                chunk = response.read(1024 * 1024)  # 1 MB chunks
                if not chunk:
                    break
                out.write(chunk)

        # Sanity check: our ResNet50 TFLite models are ~23 MB (must be > 1 MB)
        if not os.path.isfile(temp_path) or os.path.getsize(temp_path) < 1_000_000:
            raise ValueError(f"Downloaded file for '{filename}' is incomplete or invalid.")

        os.replace(temp_path, destination_path)
        size_mb = os.path.getsize(destination_path) / (1024 * 1024)
        logger.info(f"Saved {filename} to {destination_path} ({size_mb:.1f} MB)")
        return destination_path
    except Exception:
        if os.path.isfile(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass
        raise


def get_model_path(crop_key: str) -> str:
    """Return local model path if present, otherwise download into /tmp/models."""
    filename = DISEASE_CROPS[crop_key]["tflite"]

    # 1. Local development: use the file in backend/models/disease/ if it exists
    local_path = os.path.join(LOCAL_DISEASE_MODELS_DIR, filename)
    if os.path.isfile(local_path) and os.path.getsize(local_path) > 1_000_000:
        return local_path

    # 2. Serverless (/tmp/models): reuse cached file or download from Hugging Face
    tmp_path = os.path.join(TMP_MODELS_DIR, filename)
    if os.path.isfile(tmp_path) and os.path.getsize(tmp_path) > 1_000_000:
        return tmp_path

    return _download_tflite_model(filename, tmp_path)


def get_tflite_interpreter(crop_key: str) -> Any:
    """
    Lazily load and cache the TFLite Interpreter for the given crop key.
    """
    crop_key = crop_key.lower().strip()
    if crop_key not in DISEASE_CROPS:
        raise ValueError(
            f"Unsupported crop '{crop_key}'. Supported crops: {list(DISEASE_CROPS.keys())}"
        )

    # Fast path if already cached in memory
    if crop_key in _INTERPRETER_CACHE:
        return _INTERPRETER_CACHE[crop_key]

    with _cache_lock:
        if crop_key in _INTERPRETER_CACHE:
            return _INTERPRETER_CACHE[crop_key]

        model_path = get_model_path(crop_key)
        Interpreter = _get_interpreter_class()
        interpreter = Interpreter(model_path=model_path)
        interpreter.allocate_tensors()

        _INTERPRETER_CACHE[crop_key] = interpreter
        logger.info(f"Cached TFLite interpreter for crop '{crop_key}'")
        return interpreter


def get_cached_crops() -> list:
    """Return list of crop keys currently cached in memory."""
    return [k for k in _INTERPRETER_CACHE.keys() if k != "__gatekeeper__"]


def get_gatekeeper_interpreter() -> Any:
    """
    Lazily load the optional Stage-1 Crop Gatekeeper TFLite model.
    Returns None if `crop_gatekeeper.tflite` has not been trained/uploaded yet,
    so the app continues working without breaking.
    """
    cache_key = "__gatekeeper__"
    if cache_key in _INTERPRETER_CACHE:
        return _INTERPRETER_CACHE[cache_key]

    with _cache_lock:
        if cache_key in _INTERPRETER_CACHE:
            return _INTERPRETER_CACHE[cache_key]

        local_path = os.path.join(LOCAL_DISEASE_MODELS_DIR, GATEKEEPER_MODEL_FILE)
        tmp_path = os.path.join(TMP_MODELS_DIR, GATEKEEPER_MODEL_FILE)

        model_path = None
        if os.path.isfile(local_path) and os.path.getsize(local_path) > 1_000_000:
            model_path = local_path
        elif os.path.isfile(tmp_path) and os.path.getsize(tmp_path) > 1_000_000:
            model_path = tmp_path
        elif MODEL_REPO_URL:
            try:
                model_path = _download_tflite_model(GATEKEEPER_MODEL_FILE, tmp_path)
            except Exception as e:
                logger.info(f"Gatekeeper model not available ({e}); skipping Stage-1 check.")
                _INTERPRETER_CACHE[cache_key] = None
                return None

        if not model_path:
            _INTERPRETER_CACHE[cache_key] = None
            return None

        Interpreter = _get_interpreter_class()
        interpreter = Interpreter(model_path=model_path)
        interpreter.allocate_tensors()
        _INTERPRETER_CACHE[cache_key] = interpreter
        logger.info("Cached Stage-1 Crop Gatekeeper interpreter.")
        return interpreter
