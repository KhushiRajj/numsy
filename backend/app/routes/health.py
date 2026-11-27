"""Health check endpoint."""

from datetime import datetime, timezone
from fastapi import APIRouter

from app.config import MODEL_PATH
from app.services import model_service

router = APIRouter(prefix="/api", tags=["Health"])


@router.get("/health")
async def health_check():
    """Check API and model health status."""
    model_loaded = model_service.is_model_loaded()
    model_available = MODEL_PATH.exists()
    return {
        "status": "healthy",
        "model_loaded": model_loaded,
        "model_available": model_available,
        "model_ready": model_loaded and model_available,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
