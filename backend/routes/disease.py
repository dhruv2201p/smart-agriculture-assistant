"""
Plant Disease Detection Routes
==============================
Exposes `GET /api/disease/crops` and `POST /api/disease/predict`.
"""

import logging
from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from starlette.concurrency import run_in_threadpool

from backend.services.disease_service import get_supported_crops, predict_disease

router = APIRouter()
logger = logging.getLogger("disease_routes")

ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/jpg", "image/webp"}


@router.get("/api/disease/crops")
def list_supported_crops():
    """Return the 13 crops supported for leaf disease diagnosis."""
    return {"crops": get_supported_crops()}


@router.post("/api/disease/predict")
async def predict_disease_endpoint(
    file: UploadFile = File(..., description="Leaf image file"),
    crop_name: str = Form(..., description="Crop key, e.g. 'apple'"),
):
    """Diagnose foliar plant disease from an uploaded leaf image and crop key."""
    if file.content_type and file.content_type.lower() not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid image format '{file.content_type}'. Please upload a JPG, PNG, or WEBP photo.",
        )

    try:
        image_bytes = await file.read()
        if not image_bytes:
            raise HTTPException(status_code=400, detail="Uploaded image is empty.")

        result = await run_in_threadpool(
            predict_disease,
            image_bytes=image_bytes,
            crop_key=crop_name,
        )
        return {"success": True, "data": result}
    except HTTPException:
        raise
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except FileNotFoundError:
        raise HTTPException(
            status_code=503,
            detail=f"Model weights for '{crop_name}' are unavailable. Check MODEL_REPO_URL.",
        )
    except Exception as e:
        logger.error(f"Disease prediction error: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while analyzing the leaf image.",
        )
