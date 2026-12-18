"""
Health Check Routes
===================
Provides `/api/health` (and `/health` alias) so the frontend and uptime monitors
can verify the API is online without triggering any model downloads.
"""

from fastapi import APIRouter
from backend.config import GEMINI_API_KEY
from backend.services.disease_service import get_disease_health

router = APIRouter()


@router.get("/api/health")
@router.get("/health")
def health_check():
    """Return API readiness and disease module status."""
    return {
        "status": "ok",
        "service": "Smart Agriculture Assistant API",
        "gemini_configured": bool(GEMINI_API_KEY),
        "disease_module": get_disease_health(),
    }


@router.get("/api/disease/health")
def disease_health_check():
    """Return diagnostic status for the disease detection subsystem."""
    return {"status": "ok", "data": get_disease_health()}
