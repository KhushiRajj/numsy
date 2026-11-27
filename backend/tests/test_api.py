"""Backend API Tests for Digit AI."""

import base64
import io
import sys
from pathlib import Path

from fastapi.testclient import TestClient
from PIL import Image, ImageDraw

# Ensure backend/ is on sys.path
BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

from app.main import app
from app.services import model_service


def _create_digit_png_bytes(bg_color=(17, 24, 39), fg_color=(255, 255, 255)) -> bytes:
    """Create a synthetic 300x300 PNG image with a drawn digit."""
    img = Image.new("RGB", (300, 300), bg_color)
    draw = ImageDraw.Draw(img)
    draw.ellipse([(90, 60), (210, 240)], outline=fg_color, width=18)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_root_and_health():
    """Test GET / and GET /api/health."""
    with TestClient(app) as client:
        root_res = client.get("/")
        assert root_res.status_code == 200
        assert root_res.json()["status"] == "running"

        health_res = client.get("/api/health")
        assert health_res.status_code == 200
        data = health_res.json()
        assert data["status"] == "healthy"
        assert "model_loaded" in data
        assert "model_ready" in data


def test_model_info_and_metrics():
    """Test GET /api/model-info and GET /api/metrics."""
    with TestClient(app) as client:
        info_res = client.get("/api/model-info")
        assert info_res.status_code == 200

        metrics_res = client.get("/api/metrics")
        assert metrics_res.status_code == 200
        metrics_data = metrics_res.json()
        assert "available" in metrics_data


def test_predict_canvas_and_upload():
    """Test POST /api/predict with both JSON canvas base64 and file upload."""
    with TestClient(app) as client:
        if not model_service.is_model_loaded():
            return  # Skip inference assertions if model not yet trained

        png_bytes = _create_digit_png_bytes()
        b64 = "data:image/png;base64," + base64.b64encode(png_bytes).decode("utf-8")

        # 1. JSON canvas prediction
        res_canvas = client.post("/api/predict", json={"image": b64})
        assert res_canvas.status_code == 200
        body = res_canvas.json()
        assert body["status"] == "success"
        assert 0 <= body["predicted_digit"] <= 9
        assert 0 <= body["confidence"] <= 100
        assert len(body["probabilities"]) == 10

        # 2. Uploaded image prediction
        res_file = client.post(
            "/api/predict",
            files={"file": ("digit.png", png_bytes, "image/png")},
        )
        assert res_file.status_code == 200
        file_body = res_file.json()
        assert file_body["status"] == "success"
        assert 0 <= file_body["predicted_digit"] <= 9

        # 3. History endpoint should now have entries
        hist_res = client.get("/api/history")
        assert hist_res.status_code == 200
        assert hist_res.json()["count"] >= 2


def test_predict_invalid_and_blank_inputs():
    """Test blank canvas, unsupported file extension, and corrupt file handling."""
    with TestClient(app) as client:
        # Blank canvas
        blank_img = Image.new("RGB", (300, 300), (17, 24, 39))
        buf = io.BytesIO()
        blank_img.save(buf, format="PNG")
        b64_blank = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("utf-8")

        res_blank = client.post("/api/predict", json={"image": b64_blank})
        assert res_blank.status_code == 400

        # Unsupported file type
        res_txt = client.post(
            "/api/predict",
            files={"file": ("notes.txt", b"hello", "text/plain")},
        )
        assert res_txt.status_code == 400

        # Corrupt image bytes
        res_corrupt = client.post(
            "/api/predict",
            files={"file": ("bad.png", b"not-a-png", "image/png")},
        )
        assert res_corrupt.status_code == 400


def test_predict_model_unavailable():
    """Test 503 response when model is not loaded."""
    with TestClient(app) as client:
        original_model = model_service._model
        try:
            model_service._model = None
            png_bytes = _create_digit_png_bytes()
            b64 = "data:image/png;base64," + base64.b64encode(png_bytes).decode("utf-8")
            res = client.post("/api/predict", json={"image": b64})
            assert res.status_code == 503
        finally:
            model_service._model = original_model
