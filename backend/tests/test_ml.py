"""Machine Learning & Preprocessing Tests for Digit AI."""

import base64
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
import pytest

# Ensure backend/ is on sys.path
BACKEND_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = BACKEND_DIR.parent
sys.path.insert(0, str(BACKEND_DIR))
sys.path.insert(0, str(PROJECT_ROOT))

from app.ml.model_architecture import build_model
from app.ml.train import load_and_preprocess_data
from app.services.preprocessing import (
    preprocess_canvas_image,
    preprocess_uploaded_image,
)


def _create_digit_png_bytes(bg_color=(17, 24, 39), fg_color=(255, 255, 255)) -> bytes:
    """Create a synthetic 300x300 PNG image with a drawn '1'-like stroke."""
    img = Image.new("RGB", (300, 300), bg_color)
    draw = ImageDraw.Draw(img)
    draw.line([(150, 60), (150, 240)], fill=fg_color, width=16)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_mnist_loading_and_preprocessing():
    """Verify MNIST loading, shapes, normalization, one-hot encoding, and 80/20 split."""
    x_train, y_train, x_val, y_val, x_test, y_test = load_and_preprocess_data()

    assert x_train.shape == (48000, 28, 28)
    assert x_val.shape == (12000, 28, 28)
    assert x_test.shape == (10000, 28, 28)

    assert y_train.shape == (48000, 10)
    assert y_val.shape == (12000, 10)
    assert y_test.shape == (10000, 10)

    # Normalized to [0, 1]
    assert x_train.min() >= 0.0 and x_train.max() <= 1.0
    assert x_test.min() >= 0.0 and x_test.max() <= 1.0

    # One-hot encoded labels sum to 1
    assert np.allclose(y_train.sum(axis=1), 1.0)
    assert np.allclose(y_test.sum(axis=1), 1.0)


def test_model_architecture_and_prediction_probabilities():
    """Verify neural network output shape and softmax probability distribution."""
    model = build_model()
    assert model.output_shape == (None, 10)

    dummy_input = np.random.rand(1, 28, 28).astype("float32")
    preds = model.predict(dummy_input, verbose=0)

    assert preds.shape == (1, 10)
    assert np.isclose(preds.sum(), 1.0, atol=1e-5)
    assert np.all(preds >= 0.0) and np.all(preds <= 1.0)


def test_preprocess_canvas_image():
    """Verify canvas base64 preprocessing returns (1, 28, 28) normalized tensor."""
    png_bytes = _create_digit_png_bytes(bg_color=(17, 24, 39), fg_color=(255, 255, 255))
    b64 = "data:image/png;base64," + base64.b64encode(png_bytes).decode("utf-8")

    arr = preprocess_canvas_image(b64)
    assert arr.shape == (1, 28, 28)
    assert arr.min() >= 0.0 and arr.max() <= 1.0
    assert arr.max() > 0.5  # Digit stroke should be bright


def test_preprocess_uploaded_light_bg_image():
    """Verify uploaded light-background image is inverted to dark bg + light digit."""
    png_bytes = _create_digit_png_bytes(bg_color=(255, 255, 255), fg_color=(0, 0, 0))
    arr = preprocess_uploaded_image(png_bytes)

    assert arr.shape == (1, 28, 28)
    assert arr.min() >= 0.0 and arr.max() <= 1.0
    # Corner background should be dark (~0)
    assert arr[0, 0, 0] < 0.1
    assert arr.max() > 0.5


def test_preprocess_blank_canvas_raises():
    """Verify blank dark canvas raises ValueError."""
    img = Image.new("RGB", (300, 300), (17, 24, 39))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode("utf-8")

    with pytest.raises(ValueError, match="Blank"):
        preprocess_canvas_image(b64)
