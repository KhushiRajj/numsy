"""Image preprocessing utilities for digit recognition."""

import base64
import io
import logging

import numpy as np
from PIL import Image, ImageOps

from app.config import INPUT_SHAPE

logger = logging.getLogger(__name__)


def preprocess_canvas_image(base64_string: str) -> np.ndarray:
    """
    Preprocess a base64-encoded canvas image for prediction.

    Args:
        base64_string: Base64-encoded image data (without data URL prefix).

    Returns:
        numpy array of shape (1, 28, 28, 1), normalized to [0, 1].

    Raises:
        ValueError: If the image is blank or cannot be processed.
    """
    try:
        image_bytes = base64.b64decode(base64_string)
        image = Image.open(io.BytesIO(image_bytes)).convert("RGBA")
    except Exception as e:
        raise ValueError(f"Could not decode base64 image: {e}")

    return _process_image(image, from_canvas=True)


def preprocess_uploaded_image(file_bytes: bytes) -> np.ndarray:
    """
    Preprocess an uploaded image file for prediction.

    Args:
        file_bytes: Raw bytes of the uploaded image file.

    Returns:
        numpy array of shape (1, 28, 28, 1), normalized to [0, 1].

    Raises:
        ValueError: If the image is blank or cannot be processed.
    """
    try:
        image = Image.open(io.BytesIO(file_bytes))
    except Exception as e:
        raise ValueError(f"Could not open uploaded image: {e}")

    return _process_image(image, from_canvas=False)


def _process_image(image: Image.Image, from_canvas: bool = False) -> np.ndarray:
    """
    Core image processing pipeline.

    Converts to grayscale, handles transparency, resizes, normalizes.

    Args:
        image: PIL Image object.
        from_canvas: If True, expects white drawing on transparent/dark background
                     (canvas-style), and inverts accordingly.

    Returns:
        numpy array of shape (1, 28, 28, 1), normalized to [0, 1].

    Raises:
        ValueError: If the resulting image appears blank.
    """
    # Handle RGBA images (canvas drawings)
    if image.mode == "RGBA":
        # Create white background
        background = Image.new("RGBA", image.size, (0, 0, 0, 255))
        background.paste(image, mask=image.split()[3])  # Use alpha channel as mask
        image = background.convert("L")
    else:
        image = image.convert("L")

    # For canvas images, digits are typically white on black background
    # MNIST expects white digit on black background — values: 0=black bg, 255=white digit
    # If the image is predominantly light (e.g., white paper with dark digit), invert it
    img_array = np.array(image)
    mean_val = np.mean(img_array)

    if not from_canvas and mean_val > 127:
        # Uploaded image likely has light background with dark digit — invert
        image = ImageOps.invert(image)
        img_array = np.array(image)

    # Check if image is blank
    if np.max(img_array) < 10:
        raise ValueError("The image appears to be blank. Please draw a digit.")

    # Add padding to center the digit
    image = _add_padding(image)

    # Resize to 28x28 using high-quality resampling
    image = image.resize(INPUT_SHAPE, Image.LANCZOS)

    # Convert to numpy and normalize to [0, 1]
    img_array = np.array(image, dtype=np.float32) / 255.0

    # Reshape to (1, 28, 28, 1) for model input
    img_array = img_array.reshape(1, INPUT_SHAPE[0], INPUT_SHAPE[1], 1)

    return img_array


def _add_padding(image: Image.Image) -> Image.Image:
    """
    Add padding around the digit to center it, similar to MNIST preprocessing.

    Args:
        image: Grayscale PIL Image with the digit.

    Returns:
        Padded PIL Image.
    """
    img_array = np.array(image)

    # Find bounding box of non-zero pixels
    rows = np.any(img_array > 20, axis=1)
    cols = np.any(img_array > 20, axis=0)

    if not rows.any() or not cols.any():
        return image

    rmin, rmax = np.where(rows)[0][[0, -1]]
    cmin, cmax = np.where(cols)[0][[0, -1]]

    # Crop to bounding box
    cropped = image.crop((cmin, rmin, cmax + 1, rmax + 1))

    # Make it square
    w, h = cropped.size
    max_dim = max(w, h)
    square = Image.new("L", (max_dim, max_dim), 0)
    offset_x = (max_dim - w) // 2
    offset_y = (max_dim - h) // 2
    square.paste(cropped, (offset_x, offset_y))

    # Add 20% padding on each side
    padding = int(max_dim * 0.2)
    padded_size = max_dim + 2 * padding
    padded = Image.new("L", (padded_size, padded_size), 0)
    padded.paste(square, (padding, padding))

    return padded
