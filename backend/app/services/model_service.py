"""Model loading and management service."""

import logging

from app.config import MODEL_PATH

logger = logging.getLogger(__name__)

# Global model reference
_model = None


def load_model():
    """Load the trained Keras model from disk."""
    global _model
    try:
        if not MODEL_PATH.exists():
            logger.warning(f"Model file not found at {MODEL_PATH}. Train the model first.")
            _model = None
            return

        from tensorflow import keras
        _model = keras.models.load_model(str(MODEL_PATH))
        logger.info(f"Model loaded successfully from {MODEL_PATH}")

    except Exception as e:
        logger.error(f"Failed to load model: {e}", exc_info=True)
        _model = None


def is_model_loaded() -> bool:
    """Check if the model is currently loaded."""
    return _model is not None


def get_model():
    """Get the loaded model instance."""
    return _model


def get_model_info() -> dict:
    """Get information about the loaded model."""
    if _model is not None:
        try:
            from app.ml.model_architecture import get_model_info as extract_info
            info = extract_info(_model)
            info["model_loaded"] = True
            info["model_available"] = MODEL_PATH.exists()
            return info
        except Exception as e:
            logger.warning(f"Could not get detailed model info: {e}")
            return {
                "model_loaded": True,
                "model_path": str(MODEL_PATH),
                "model_available": MODEL_PATH.exists(),
            }
    else:
        return {
            "model_loaded": False,
            "model_path": str(MODEL_PATH),
            "model_available": MODEL_PATH.exists(),
        }
