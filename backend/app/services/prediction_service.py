"""Prediction service for digit recognition."""

import logging
from datetime import datetime, timezone

import numpy as np

from app.services import model_service

logger = logging.getLogger(__name__)

# In-memory prediction history (max 20 items)
prediction_history: list[dict] = []

MAX_HISTORY = 20


def predict(preprocessed_image: np.ndarray) -> dict:
    """
    Run prediction on a preprocessed image.

    Args:
        preprocessed_image: numpy array of shape (1, 28, 28, 1), normalized.

    Returns:
        dict with predicted_digit, confidence, probabilities, and status.

    Raises:
        RuntimeError: If model is not loaded.
    """
    model = model_service.get_model()
    if model is None:
        raise RuntimeError("Model is not loaded. Train the model first.")

    # Run inference
    predictions = model.predict(preprocessed_image, verbose=0)
    probabilities = predictions[0]

    # Get predicted digit and confidence
    predicted_digit = int(np.argmax(probabilities))
    confidence = round(float(np.max(probabilities)) * 100, 2)

    # Build probabilities dict for all digits
    prob_dict = {str(i): round(float(probabilities[i]), 4) for i in range(10)}

    # Build result
    result = {
        "predicted_digit": predicted_digit,
        "confidence": confidence,
        "probabilities": prob_dict,
        "status": "success",
    }

    # Add to prediction history
    history_entry = {
        **result,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    prediction_history.append(history_entry)

    # Trim history to max size
    if len(prediction_history) > MAX_HISTORY:
        del prediction_history[: len(prediction_history) - MAX_HISTORY]

    logger.info(f"Predicted digit: {predicted_digit} (confidence: {confidence}%)")
    return result


def get_history() -> list[dict]:
    """Return the recent prediction history."""
    return list(prediction_history)
