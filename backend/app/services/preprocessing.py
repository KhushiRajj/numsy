"""
Image Preprocessing Module
===========================
Prepares images (from canvas drawings or uploaded files) to match
the MNIST format expected by the neural network: 28x28 grayscale,
dark background with light digit, normalized to [0, 1].
"""

import base64
import io

import numpy as np
from PIL import Image, ImageOps


# =====================================================================
# Public API
# =====================================================================

def preprocess_canvas_image(base64_string):
    """
    Preprocess a base64-encoded image from the drawing canvas.

    The canvas already uses dark background + white strokes (MNIST convention).

    Args:
        base64_string: Base64-encoded PNG from the HTML canvas

    Returns:
        numpy array of shape (1, 28, 28), values in [0, 1]

    Raises:
        ValueError: If the canvas is blank (no digit drawn)
    """
    # Remove data URL prefix if present (e.g. "data:image/png;base64,...")
    if ',' in base64_string:
        base64_string = base64_string.split(',', 1)[1]

    # Decode base64 to image bytes
    image_bytes = base64.b64decode(base64_string)
    image = Image.open(io.BytesIO(image_bytes))

    # Convert RGBA to grayscale — handle transparency by compositing on black
    if image.mode == 'RGBA':
        # Create black background and paste image with alpha
        background = Image.new('RGB', image.size, (0, 0, 0))
        background.paste(image, mask=image.split()[3])  # Use alpha channel as mask
        image = background.convert('L')
    else:
        image = image.convert('L')

    # Convert to numpy array
    img_array = np.array(image, dtype=np.float32)

    # Check if the canvas is blank
    if is_blank_image(img_array):
        raise ValueError("Blank canvas — please draw a digit before submitting.")

    # Process the digit image to match MNIST format
    processed = _process_digit_image(img_array)

    # Normalize to [0, 1]
    processed = processed / 255.0

    # Add batch dimension: (28, 28) -> (1, 28, 28)
    return processed.reshape(1, 28, 28)


def preprocess_uploaded_image(file_bytes):
    """
    Preprocess an uploaded image file.

    Handles both light-background (white paper) and dark-background images
    by detecting the background color and inverting if necessary.

    Args:
        file_bytes: Raw bytes of the uploaded image file

    Returns:
        numpy array of shape (1, 28, 28), values in [0, 1]

    Raises:
        ValueError: If the image is blank or cannot be processed
    """
    try:
        image = Image.open(io.BytesIO(file_bytes))
    except Exception:
        raise ValueError("Could not open the uploaded file. Please upload a valid image.")

    # Convert to grayscale
    if image.mode == 'RGBA':
        background = Image.new('RGB', image.size, (255, 255, 255))
        background.paste(image, mask=image.split()[3])
        image = background.convert('L')
    else:
        image = image.convert('L')

    img_array = np.array(image, dtype=np.float32)

    # Detect background brightness (sample border pixels)
    if _has_light_background(img_array):
        # Light background (e.g. white paper with dark ink) — invert
        # so digit becomes light on dark, matching MNIST convention
        img_array = 255.0 - img_array

    # Check for blank image
    if is_blank_image(img_array):
        raise ValueError("The uploaded image appears to be blank.")

    # Process digit
    processed = _process_digit_image(img_array)

    # Normalize to [0, 1]
    processed = processed / 255.0

    return processed.reshape(1, 28, 28)


def is_blank_image(img_array, threshold=10):
    """
    Check if an image is essentially blank (very few bright pixels).

    Args:
        img_array: 2D numpy array (grayscale pixel values)
        threshold: Minimum number of "bright" pixels to be non-blank

    Returns:
        True if the image is considered blank
    """
    # Count pixels significantly brighter than dark canvas background (#111827 ~ 23)
    bright_pixels = np.sum(img_array > 50)
    return bool(bright_pixels < threshold)


# =====================================================================
# Private Helpers
# =====================================================================

def _has_light_background(img_array):
    """
    Determine if the image has a light background by sampling border pixels.

    Returns True if the border region is predominantly light (>128 mean).
    """
    h, w = img_array.shape
    border_size = max(2, min(h, w) // 10)

    # Sample all four borders
    top = img_array[:border_size, :].mean()
    bottom = img_array[-border_size:, :].mean()
    left = img_array[:, :border_size].mean()
    right = img_array[:, -border_size:].mean()

    border_mean = (top + bottom + left + right) / 4.0
    return border_mean > 128


def _process_digit_image(img_array):
    """
    Process a grayscale image to MNIST-like format:
        1. Find the bounding box of the digit
        2. Crop with margin
        3. Resize to fit within 20x20 (keeping aspect ratio)
        4. Center on a 28x28 canvas

    Args:
        img_array: 2D numpy array, grayscale, digit should be light on dark bg

    Returns:
        28x28 numpy array (uint8 scale, 0-255)
    """
    # --- Step 1: Find bounding box of non-background pixels ---
    # Subtract dark background level so background becomes pure 0 (matching MNIST)
    bg_level = float(np.percentile(img_array, 10))
    cleaned = np.clip(img_array - bg_level, 0, 255)
    if cleaned.max() > 0:
        cleaned = (cleaned / cleaned.max()) * 255.0

    # Threshold to find digit pixels
    binary = cleaned > 35  # Pixels brighter than 35 are "digit"

    # Find rows and columns that contain digit pixels
    rows = np.any(binary, axis=1)
    cols = np.any(binary, axis=0)

    if not rows.any() or not cols.any():
        # No digit found — return blank canvas
        return np.zeros((28, 28), dtype=np.float32)

    # Bounding box coordinates
    r_min, r_max = np.where(rows)[0][[0, -1]]
    c_min, c_max = np.where(cols)[0][[0, -1]]

    # --- Step 2: Crop to bounding box with a small margin ---
    margin = max(2, int(0.05 * max(r_max - r_min, c_max - c_min)))
    r_min = max(0, r_min - margin)
    r_max = min(img_array.shape[0] - 1, r_max + margin)
    c_min = max(0, c_min - margin)
    c_max = min(img_array.shape[1] - 1, c_max + margin)

    cropped = cleaned[r_min:r_max + 1, c_min:c_max + 1]

    # --- Step 3: Resize to fit within 20x20 keeping aspect ratio ---
    cropped_pil = Image.fromarray(cropped.astype(np.uint8))
    digit_size = 20
    h, w = cropped.shape
    scale = digit_size / max(h, w)
    new_h = max(1, int(h * scale))
    new_w = max(1, int(w * scale))
    resized = cropped_pil.resize((new_w, new_h), Image.LANCZOS)

    # --- Step 4: Center on a 28x28 black canvas ---
    canvas = Image.new('L', (28, 28), 0)  # Black background
    paste_x = (28 - new_w) // 2
    paste_y = (28 - new_h) // 2
    canvas.paste(resized, (paste_x, paste_y))

    return np.array(canvas, dtype=np.float32)
