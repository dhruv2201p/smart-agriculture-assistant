"""
Crop Recommendation Routes
==========================
Exposes `POST /api/crop/predict` to recommend a crop from soil & weather values.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from backend.services.crop_service import predict_crop

router = APIRouter()


class CropRequest(BaseModel):
    nitrogen: float = Field(..., ge=0, le=500, description="Nitrogen content (kg/ha)")
    phosphorus: float = Field(..., ge=0, le=500, description="Phosphorus content (kg/ha)")
    potassium: float = Field(..., ge=0, le=500, description="Potassium content (kg/ha)")
    temperature: float = Field(..., ge=-20, le=65, description="Temperature (C)")
    humidity: float = Field(..., ge=0, le=100, description="Relative humidity (%)")
    ph: float = Field(..., ge=1, le=14, description="Soil pH")
    rainfall: float = Field(..., ge=0, le=3000, description="Rainfall (mm)")


@router.post("/api/crop/predict")
async def predict_crop_endpoint(payload: CropRequest):
    """Predict the most suitable crop from soil and weather inputs."""
    try:
        result = await run_in_threadpool(
            predict_crop,
            nitrogen=payload.nitrogen,
            phosphorus=payload.phosphorus,
            potassium=payload.potassium,
            temperature=payload.temperature,
            humidity=payload.humidity,
            ph=payload.ph,
            rainfall=payload.rainfall,
        )
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Crop prediction failed: {str(e)}")
