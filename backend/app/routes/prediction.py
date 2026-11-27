"""Prediction endpoint for digit recognition."""

import logging
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, File, Form, Request, UploadFile, HTTPException

from app.config import ALLOWED_EXTENSIONS, MAX_FILE_SIZE
from app.services import model_service, prediction_service
from app.services.preprocessing import preprocess_canvas_image, preprocess_uploaded_image

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["Prediction"])


@router.post("/predict")
async def predict_digit(
    request: Request,
    image: Optional[str] = Form(None),
    file: Optional[UploadFile] = File(None),
):
    """
    Predict a handwritten digit.

    Accepts either:
    - JSON body {"image": "<base64>"} (from canvas)
    - Form field 'image': base64-encoded image string
    - File upload 'file': an image file (.png, .jpg, .jpeg)
    """
    try:
        preprocessed = None

        if file is not None:
            # Validate file extension
            ext = Path(file.filename).suffix.lower() if file.filename else ""
            if ext not in ALLOWED_EXTENSIONS:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid file type '{ext}'. Allowed: {', '.join(sorted(ALLOWED_EXTENSIONS))}",
                )

            # Read and validate file size
            file_bytes = await file.read()
            if len(file_bytes) == 0:
                raise HTTPException(status_code=400, detail="Uploaded file is empty.")
            if len(file_bytes) > MAX_FILE_SIZE:
                raise HTTPException(
                    status_code=400,
                    detail=f"File too large. Maximum size is {MAX_FILE_SIZE // (1024 * 1024)}MB.",
                )

            preprocessed = preprocess_uploaded_image(file_bytes)

        else:
            # Check form field first, then JSON body
            image_data = image
            if image_data is None:
                content_type = request.headers.get("content-type", "")
                if "application/json" in content_type:
                    try:
                        body = await request.json()
                        if isinstance(body, dict):
                            image_data = body.get("image")
                    except Exception:
                        raise HTTPException(status_code=400, detail="Invalid JSON payload.")

            if not image_data or not isinstance(image_data, str):
                raise HTTPException(
                    status_code=400,
                    detail="No image provided. Send either a base64 'image' field or upload a 'file'.",
                )

            preprocessed = preprocess_canvas_image(image_data)

        # Check model is loaded
        if not model_service.is_model_loaded():
            raise HTTPException(
                status_code=503,
                detail="Model is not loaded. Please train the model first.",
            )

        # Run prediction
        result = prediction_service.predict(preprocessed)
        return result

    except HTTPException:
        raise
    except ValueError as e:
        logger.warning(f"Invalid image input: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Prediction failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="An error occurred during prediction. Please try again.",
        )
