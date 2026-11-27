"""Model info and metrics endpoints."""

import json
import logging
from datetime import datetime, timezone

from fastapi import APIRouter

from app.config import METRICS_PATH, RESULTS_DIR, MODEL_PATH
from app.services import model_service, prediction_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["Model Info"])


@router.get("/model-info")
async def get_model_info():
    """Get information about the loaded model."""
    if model_service.is_model_loaded():
        info = model_service.get_model_info()

        # Add training status from metrics file
        if METRICS_PATH.exists():
            try:
                with open(METRICS_PATH, "r") as f:
                    metrics_data = json.load(f)
                info["training_status"] = "trained"
                info["training_date"] = metrics_data.get("training_date", None)
            except (json.JSONDecodeError, IOError) as e:
                logger.warning(f"Could not read metrics file: {e}")
                info["training_status"] = "unknown"
                info["training_date"] = None
        else:
            info["training_status"] = "trained"
            info["training_date"] = None

        return info
    else:
        return {
            "model_loaded": False,
            "model_available": MODEL_PATH.exists(),
            "training_status": "not_trained",
            "training_date": None,
            "message": "Model is not loaded. Train the model first.",
        }


@router.get("/metrics")
async def get_metrics():
    """Get training metrics and evaluation results."""
    if not METRICS_PATH.exists():
        return {
            "available": False,
            "message": "Model has not been trained yet. Train the model to see metrics.",
        }

    try:
        with open(METRICS_PATH, "r") as f:
            metrics_data = json.load(f)

        # Add URLs for static image assets if they exist
        confusion_matrix_path = RESULTS_DIR / "confusion_matrix.png"
        training_history_path = RESULTS_DIR / "training_history.png"

        if confusion_matrix_path.exists():
            metrics_data["confusion_matrix_url"] = "/api/results/confusion_matrix.png"

        if training_history_path.exists():
            metrics_data["training_history_url"] = "/api/results/training_history.png"

        metrics_data["available"] = True
        return metrics_data

    except (json.JSONDecodeError, IOError) as e:
        logger.error(f"Failed to load metrics: {e}")
        return {
            "available": False,
            "message": "Failed to load metrics data.",
        }


@router.get("/history")
async def get_prediction_history():
    """Get recent prediction history."""
    history = prediction_service.get_history()
    return {
        "predictions": history,
        "count": len(history),
    }
