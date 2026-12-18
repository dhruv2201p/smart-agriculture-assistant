"""
Smart Agriculture Assistant - FastAPI App
=======================================
Creates the FastAPI application, configures CORS, and mounts all API routers.
"""

import os
import sys
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Allow imports like `from backend.config import ...` whether run from root or backend/
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from backend.config import CORS_ORIGINS
from backend.routes.health import router as health_router
from backend.routes.crop import router as crop_router
from backend.routes.disease import router as disease_router
from backend.routes.chat import router as chat_router

app = FastAPI(
    title="Smart Agriculture Assistant API",
    description="Crop recommendation, plant leaf disease detection, and Gemini farming chatbot.",
    version="2.0.0",
)

# Enable CORS so the frontend (or local Vite dev server) can call the API
allow_all = "*" in CORS_ORIGINS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if allow_all else CORS_ORIGINS,
    allow_credentials=not allow_all,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register modular route files
app.include_router(health_router)
app.include_router(crop_router)
app.include_router(disease_router)
app.include_router(chat_router)


@app.get("/")
def root():
    """Quick root response for local development."""
    return {
        "status": "ok",
        "service": "Smart Agriculture Assistant API",
        "health": "/api/health",
        "docs": "/docs",
    }


if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv("PORT", 8000))
    uvicorn.run("backend.main:app", host="0.0.0.0", port=port, reload=True)
