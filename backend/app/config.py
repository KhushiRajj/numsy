"""Application configuration module."""

from pathlib import Path

# Directory paths
BACKEND_DIR = Path(__file__).resolve().parent.parent  # points to backend/
PROJECT_ROOT = BACKEND_DIR.parent
MODEL_PATH = BACKEND_DIR / "models" / "digit_model.keras"
RESULTS_DIR = BACKEND_DIR / "results"
METRICS_PATH = RESULTS_DIR / "metrics.json"

# File upload settings
ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg"}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB

# CORS settings
CORS_ORIGINS = [
    "http://localhost:5173",
    "http://localhost:3000",
    "http://127.0.0.1:5173",
    "http://127.0.0.1:3000",
]

# Model settings
INPUT_SHAPE = (28, 28)
NUM_CLASSES = 10
