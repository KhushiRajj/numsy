"""FastAPI entry point for Digit AI API."""

import logging
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.config import CORS_ORIGINS, RESULTS_DIR
from app.services import model_service
from app.routes import health, prediction, metrics
from app.utils.logging_config import setup_logging

# Setup logging
logger = setup_logging()

# Create FastAPI app
app = FastAPI(
    title="Digit AI API",
    description="API for handwritten digit recognition using a Feedforward Neural Network trained on MNIST",
    version="1.0.0",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router)
app.include_router(prediction.router)
app.include_router(metrics.router)

# Mount static files for results (confusion matrix, training history images)
if RESULTS_DIR.exists():
    app.mount("/api/results", StaticFiles(directory=str(RESULTS_DIR)), name="results")
else:
    # Create results directory and mount it
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    app.mount("/api/results", StaticFiles(directory=str(RESULTS_DIR)), name="results")


@app.on_event("startup")
async def startup_event():
    """Load model on application startup."""
    logger.info("Starting Digit AI API...")
    model_service.load_model()
    if model_service.is_model_loaded():
        logger.info("Model loaded successfully on startup.")
    else:
        logger.warning("Model not loaded on startup. Train the model first.")


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint."""
    return {
        "message": "Digit AI API",
        "status": "running",
        "version": "1.0.0",
    }


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    """Handle uncaught exceptions."""
    logger.error(f"Unhandled error on {request.url.path}: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "detail": "An internal server error occurred. Please try again later.",
            "status": "error",
        },
    )
