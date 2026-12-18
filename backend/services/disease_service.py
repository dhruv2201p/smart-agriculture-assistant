"""
Plant Disease Detection Service
===============================
Preprocesses uploaded leaf images identically to training, runs TFLite ResNet50
inference via the lazy model loader, and returns top-3 predictions with remedies.
"""

from io import BytesIO
import json
import logging
from typing import Any, Dict, List
import numpy as np
from PIL import Image

from backend.config import (
    CONFIDENCE_THRESHOLD,
    DISEASE_CROPS,
    GATEKEEPER_THRESHOLD,
    GEMINI_API_KEY,
    IMAGE_SIZE,
    MAX_IMAGE_SIZE_BYTES,
    MODEL_REPO_URL,
)
from backend.services.treatments import get_treatment_advisory
from backend.utils.model_loader import (
    get_cached_crops,
    get_gatekeeper_interpreter,
    get_tflite_interpreter,
)

logger = logging.getLogger("disease_service")


def get_supported_crops() -> List[Dict[str, str]]:
    """Return all 13 supported crop keys and display names."""
    return [{"key": key, "name": info["name"]} for key, info in DISEASE_CROPS.items()]


def preprocess_leaf_image(image_bytes: bytes) -> np.ndarray:
    """
    Prepare an uploaded image so it matches the ResNet50 training pipeline:
    1. Decode and verify the image bytes with Pillow.
    2. Convert to 3-channel RGB (handles PNG alpha or grayscale images).
    3. Resize to (224, 224) using bilinear interpolation.
    4. Divide pixel values by 255.0 to get [0.0, 1.0] float32.

    Why divide by 255.0 instead of calling ResNet50 `preprocess_input` here?
    Because during training (`disease_model.ipynb`), we added `Rescaling(scale=255.0)`
    and `ResNet50.preprocess_input` as layers INSIDE the saved model itself.
    So the exported `.tflite` model expects [0.0, 1.0] inputs and applies ResNet50
    preprocessing internally. Calling `preprocess_input` again would double-scale pixels!
    """
    if not image_bytes:
        raise ValueError("Uploaded image file is empty.")

    if len(image_bytes) > MAX_IMAGE_SIZE_BYTES:
        size_mb = len(image_bytes) / (1024 * 1024)
        max_mb = MAX_IMAGE_SIZE_BYTES / (1024 * 1024)
        raise ValueError(f"Image size ({size_mb:.1f} MB) exceeds {max_mb:.1f} MB limit.")

    try:
        stream = BytesIO(image_bytes)
        img = Image.open(stream)
        img.verify()
        stream.seek(0)
        img = Image.open(stream)
    except Exception:
        raise ValueError("Invalid or corrupted image file. Please upload a JPG, PNG, or WEBP photo.")

    if img.mode != "RGB":
        img = img.convert("RGB")

    img = img.resize(IMAGE_SIZE, Image.Resampling.BILINEAR)
    img_array = np.asarray(img, dtype=np.float32) / 255.0
    return np.expand_dims(img_array, axis=0)  # Shape: (1, 224, 224, 3)


def verify_crop_with_gemini(image_bytes: bytes, selected_crop: str):
    """
    Stage-1 Gatekeeper using Gemini Vision:
    1. Checks whether the uploaded photo is a plant leaf.
    2. Checks whether it matches the crop selected in the dropdown.
    3. Checks if the leaf clearly shows a disease NOT in our trained classes.

    Returns (gemini_ran: bool, unseen_info: dict | None).
    """
    if not GEMINI_API_KEY or GEMINI_API_KEY == "your_gemini_api_key_here":
        return False, None

    try:
        from google import genai
        from google.genai import types
    except ImportError:
        return False, None

    crop_display = DISEASE_CROPS[selected_crop]["name"]
    known_classes = ", ".join(DISEASE_CROPS[selected_crop]["labels"])
    prompt = (
        f"You are a strict plant-leaf image validator. The user selected '{crop_display}'.\n"
        f"Our {crop_display} model only knows these classes: [{known_classes}].\n"
        "Inspect this image and reply ONLY with JSON:\n"
        '{"is_leaf": true/false, "matches_crop": true/false, '
        '"detected_subject": "short label", "unseen_disease": true/false, '
        '"suspected_disease": "short disease name or empty"}\n'
        "Rules:\n"
        "- is_leaf is false if the image is not a plant/tree leaf (e.g. person, car, animal, blank).\n"
        f"- matches_crop is false if it is clearly a different plant than {crop_display}.\n"
        "- If unsure between similar leaves, set matches_crop to true.\n"
        "- Set unseen_disease to true ONLY if the leaf clearly shows a specific disease "
        "that is NOT in the known classes list above."
    )

    try:
        client = genai.Client(api_key=GEMINI_API_KEY)
        for model_name in ("gemini-3.5-flash-lite", "gemini-flash-lite-latest"):
            try:
                resp = client.models.generate_content(
                    model=model_name,
                    contents=[
                        types.Part.from_bytes(data=image_bytes, mime_type="image/jpeg"),
                        prompt,
                    ],
                    config=types.GenerateContentConfig(
                        temperature=0.0,
                        response_mime_type="application/json",
                    ),
                )
                if resp and resp.text:
                    data = json.loads(resp.text.strip())
                    is_leaf = bool(data.get("is_leaf", True))
                    matches_crop = bool(data.get("matches_crop", True))
                    subject = str(data.get("detected_subject", "another object")).strip()
                    unseen_disease = bool(data.get("unseen_disease", False))
                    suspected = str(data.get("suspected_disease", "")).strip()

                    if not is_leaf:
                        raise ValueError(
                            f"Not a plant leaf: This image appears to be {subject}. "
                            "Please upload a clear plant leaf photo."
                        )
                    if not matches_crop:
                        raise ValueError(
                            f"Wrong leaf image: This looks like {subject}, not {crop_display}. "
                            f"Please select the matching crop or upload a {crop_display} leaf photo."
                        )
                    unseen_info = (
                        {"suspected_disease": suspected}
                        if unseen_disease
                        else None
                    )
                    return True, unseen_info
            except ValueError:
                raise
            except Exception:
                continue
    except ValueError:
        raise
    except Exception as e:
        logger.warning(f"Gemini Vision gatekeeper skipped: {e}")

    return False, None


def verify_crop_match(input_batch: np.ndarray, selected_crop: str) -> None:
    """
    Stage-1 Gatekeeper check: if `crop_gatekeeper.tflite` is available and
    confidently predicts a different crop (>= GATEKEEPER_THRESHOLD), reject
    the mismatched upload with a clear error message.
    """
    if selected_crop == "plant_wild":
        return

    gatekeeper = get_gatekeeper_interpreter()
    if gatekeeper is None:
        return

    in_det = gatekeeper.get_input_details()
    out_det = gatekeeper.get_output_details()
    gatekeeper.set_tensor(in_det[0]["index"], input_batch)
    gatekeeper.invoke()
    probs = gatekeeper.get_tensor(out_det[0]["index"])[0]

    gatekeeper_labels = sorted(DISEASE_CROPS.keys())
    best_idx = int(np.argmax(probs))
    predicted_crop = gatekeeper_labels[best_idx]
    confidence = float(probs[best_idx])

    if predicted_crop != selected_crop and predicted_crop != "plant_wild" and confidence >= GATEKEEPER_THRESHOLD:
        pred_name = DISEASE_CROPS[predicted_crop]["name"]
        sel_name = DISEASE_CROPS[selected_crop]["name"]
        raise ValueError(
            f"Wrong leaf image: This looks like a {pred_name} leaf ({confidence * 100:.1f}% confidence), "
            f"not {sel_name}. Please select {pred_name} or upload a {sel_name} leaf photo."
        )


def predict_disease(image_bytes: bytes, crop_key: str) -> Dict[str, Any]:
    """Run TFLite inference on a leaf image and return diagnosis + treatment."""
    crop_key = crop_key.lower().strip()
    if crop_key not in DISEASE_CROPS:
        raise ValueError(
            f"Unsupported crop '{crop_key}'. Supported crops: {list(DISEASE_CROPS.keys())}"
        )

    # 1. Preprocess image
    input_batch = preprocess_leaf_image(image_bytes)

    # 2. Stage-1 Gatekeeper: Gemini Vision first, then TFLite gatekeeper fallback
    gemini_ran, unseen_info = verify_crop_with_gemini(image_bytes, crop_key)
    if not gemini_ran:
        verify_crop_match(input_batch, crop_key)

    # 3. Lazily load and cache the TFLite interpreter for this crop
    interpreter = get_tflite_interpreter(crop_key)
    input_details = interpreter.get_input_details()
    output_details = interpreter.get_output_details()

    interpreter.set_tensor(input_details[0]["index"], input_batch)
    interpreter.invoke()
    probabilities = interpreter.get_tensor(output_details[0]["index"])[0]

    # 3. Map probabilities to class names from config.py
    labels = DISEASE_CROPS[crop_key]["labels"]
    top_k = min(3, len(labels))
    top_indices = np.argsort(probabilities)[::-1][:top_k]

    top_predictions = [
        {
            "disease": labels[idx],
            "confidence": round(float(probabilities[idx]) * 100.0, 2),
        }
        for idx in top_indices
    ]

    best_class = top_predictions[0]["disease"]
    best_conf = top_predictions[0]["confidence"]
    best_fraction = float(probabilities[top_indices[0]])
    is_uncertain = best_fraction < CONFIDENCE_THRESHOLD

    if unseen_info is not None:
        suspected = unseen_info.get("suspected_disease") or "an unlisted condition"
        is_uncertain = True
        is_healthy = False
        disease_display = f"Unseen Disease ({suspected}) — not in trained classes"
        status_message = (
            f"This {DISEASE_CROPS[crop_key]['name']} leaf appears to show {suspected}, "
            f"which is outside the {len(labels)} classes this model was trained on. "
            "Please consult a local agronomist or ask the AI Chatbot."
        )
    elif is_uncertain:
        disease_display = "Uncertain - please upload a clearer leaf image"
        status_message = (
            f"Prediction confidence ({best_conf:.1f}%) is below the "
            f"{CONFIDENCE_THRESHOLD * 100:.0f}% threshold. Please upload a clearer leaf photo."
        )
        is_healthy = False
    else:
        disease_display = best_class
        is_healthy = "healthy" in best_class.lower() or "fresh" in best_class.lower()
        status_message = (
            "Leaf appears healthy with no visible disease symptoms."
            if is_healthy
            else f"Pathology detected: {best_class} ({best_conf:.1f}% confidence)."
        )

    treatment = get_treatment_advisory(
        crop_key=crop_key,
        disease_name=best_class,
        is_healthy=is_healthy,
        is_uncertain=is_uncertain,
    )

    return {
        "plant": DISEASE_CROPS[crop_key]["name"],
        "crop_key": crop_key,
        "disease": disease_display,
        "raw_disease": best_class,
        "confidence": best_conf,
        "is_healthy": is_healthy,
        "is_uncertain": is_uncertain,
        "status_message": status_message,
        "threshold": round(CONFIDENCE_THRESHOLD * 100.0, 1),
        "top_predictions": top_predictions,
        "treatment": treatment,
    }


def get_disease_health() -> Dict[str, Any]:
    """Return status of the disease detection module without loading models."""
    cached = get_cached_crops()
    return {
        "status": "ok",
        "supported_crops_count": len(DISEASE_CROPS),
        "cached_crops": cached,
        "model_loaded": len(cached) > 0,
        "confidence_threshold": CONFIDENCE_THRESHOLD,
        "model_repo_configured": bool(MODEL_REPO_URL),
    }
