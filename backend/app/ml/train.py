"""
Model Training Script
======================
Loads the MNIST dataset, preprocesses it, trains the neural network,
evaluates performance, and saves everything.

Usage (from project root):
    python -m backend.app.ml.train

Or directly:
    cd backend
    python -m app.ml.train
"""

import os
import sys
from pathlib import Path

import numpy as np
import tensorflow as tf
from tensorflow import keras

# ---------------------
# Path Configuration
# ---------------------
# This file lives at: backend/app/ml/train.py
# Project root is 3 levels up from backend/
_THIS_DIR = Path(__file__).resolve().parent          # backend/app/ml/
_BACKEND_DIR = _THIS_DIR.parent.parent                # backend/
PROJECT_ROOT = _BACKEND_DIR.parent                    # project root

MODEL_DIR = _BACKEND_DIR / 'models'
RESULTS_DIR = _BACKEND_DIR / 'results'
MODEL_PATH = MODEL_DIR / 'digit_model.keras'

# Ensure directories exist
MODEL_DIR.mkdir(parents=True, exist_ok=True)
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# Add project root to path so imports work
sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.ml.model_architecture import build_model
from backend.app.ml.evaluate import evaluate_model

# ---------------------
# Reproducibility
# ---------------------
SEED = 42
tf.random.set_seed(SEED)
np.random.seed(SEED)

# ---------------------
# Training Configuration
# ---------------------
EPOCHS = 20            # Maximum number of training epochs
BATCH_SIZE = 128       # Samples per gradient update
PATIENCE = 5           # Early stopping patience (epochs without improvement)


def load_and_preprocess_data():
    """
    Load the MNIST dataset and preprocess it for training.

    Steps:
        1. Load MNIST from Keras datasets
        2. Print dataset shapes for inspection
        3. Normalize pixel values to [0, 1]
        4. One-hot encode labels
        5. Split training data into 80% train / 20% validation

    Returns:
        x_train, y_train, x_val, y_val, x_test, y_test
    """
    print("\n" + "=" * 60)
    print("  LOADING MNIST DATASET")
    print("=" * 60)

    # Step 1: Load MNIST
    (x_train_full, y_train_full), (x_test, y_test) = keras.datasets.mnist.load_data()

    # Step 2: Inspect shapes
    print(f"  Training set  : {x_train_full.shape} images, {y_train_full.shape} labels")
    print(f"  Test set      : {x_test.shape} images, {y_test.shape} labels")
    print(f"  Image shape   : {x_train_full.shape[1:]} (28x28 grayscale)")
    print(f"  Label range   : {y_train_full.min()} to {y_train_full.max()}")
    print(f"  Data type     : {x_train_full.dtype}")

    # Check for any NaN or invalid values
    if np.isnan(x_train_full).any() or np.isnan(x_test).any():
        print("  WARNING: NaN values found in dataset!")
    else:
        print("  Data quality  : No NaN or invalid values found")

    # Step 3: Normalize pixel values from [0, 255] to [0.0, 1.0]
    x_train_full = x_train_full.astype('float32') / 255.0
    x_test = x_test.astype('float32') / 255.0
    print(f"  Normalized    : pixel range [{x_train_full.min()}, {x_train_full.max()}]")

    # Step 4: One-hot encode labels (e.g., 3 -> [0,0,0,1,0,0,0,0,0,0])
    num_classes = 10
    y_train_full = keras.utils.to_categorical(y_train_full, num_classes)
    y_test = keras.utils.to_categorical(y_test, num_classes)
    print(f"  One-hot shape : {y_train_full.shape} (10 classes)")

    # Step 5: Split training data — 80% training, 20% validation
    split_index = 48000  # 80% of 60,000
    x_train = x_train_full[:split_index]
    y_train = y_train_full[:split_index]
    x_val = x_train_full[split_index:]
    y_val = y_train_full[split_index:]

    print(f"\n  Final splits:")
    print(f"    Training    : {x_train.shape[0]} samples")
    print(f"    Validation  : {x_val.shape[0]} samples")
    print(f"    Test        : {x_test.shape[0]} samples")

    return x_train, y_train, x_val, y_val, x_test, y_test


def train_model():
    """
    Complete training pipeline:
        1. Load and preprocess data
        2. Build neural network
        3. Train with early stopping
        4. Save model
        5. Evaluate and save metrics
    """
    # Load data
    x_train, y_train, x_val, y_val, x_test, y_test = load_and_preprocess_data()

    # Build the neural network
    print("\n" + "=" * 60)
    print("  BUILDING NEURAL NETWORK")
    print("=" * 60)
    model = build_model()
    model.summary()

    # Early stopping: stop training if validation loss doesn't improve
    early_stopping = keras.callbacks.EarlyStopping(
        monitor='val_loss',
        patience=PATIENCE,
        restore_best_weights=True,     # Restore the best model weights
        verbose=1
    )

    # Train the model
    print("\n" + "=" * 60)
    print("  TRAINING MODEL")
    print("=" * 60)
    print(f"  Epochs     : {EPOCHS} (max, with early stopping)")
    print(f"  Batch size : {BATCH_SIZE}")
    print(f"  Patience   : {PATIENCE}")
    print()

    history = model.fit(
        x_train, y_train,
        epochs=EPOCHS,
        batch_size=BATCH_SIZE,
        validation_data=(x_val, y_val),
        callbacks=[early_stopping],
        verbose=1
    )

    # Save the trained model
    print("\n" + "=" * 60)
    print("  SAVING MODEL")
    print("=" * 60)
    model.save(str(MODEL_PATH))
    print(f"  Model saved to: {MODEL_PATH}")

    # Evaluate the model and generate reports
    print("\n" + "=" * 60)
    print("  EVALUATING MODEL")
    print("=" * 60)
    metrics = evaluate_model(model, x_test, y_test, history, str(RESULTS_DIR))

    # Print summary
    print("\n" + "=" * 60)
    print("  TRAINING COMPLETE — SUMMARY")
    print("=" * 60)
    print(f"  Training Accuracy   : {metrics['training_accuracy']:.4f} ({metrics['training_accuracy']*100:.2f}%)")
    print(f"  Validation Accuracy : {metrics['validation_accuracy']:.4f} ({metrics['validation_accuracy']*100:.2f}%)")
    print(f"  Test Accuracy       : {metrics['test_accuracy']:.4f} ({metrics['test_accuracy']*100:.2f}%)")
    print(f"  Training Loss       : {metrics['training_loss']:.4f}")
    print(f"  Validation Loss     : {metrics['validation_loss']:.4f}")
    print(f"  Test Loss           : {metrics['test_loss']:.4f}")
    print(f"  Epochs Trained      : {metrics['epochs_trained']}")
    print(f"\n  Model file : {MODEL_PATH}")
    print(f"  Metrics    : {RESULTS_DIR / 'metrics.json'}")
    print(f"  Plots      : {RESULTS_DIR / 'training_history.png'}")
    print(f"  Confusion  : {RESULTS_DIR / 'confusion_matrix.png'}")
    print("=" * 60)

    return model, metrics


# ------------------------------------------------------------------
# Run training when this script is executed directly
# ------------------------------------------------------------------
if __name__ == '__main__':
    print("\n╔══════════════════════════════════════════════════════╗")
    print("║     DIGIT AI — Model Training Script                ║")
    print("║     Handwritten Digit Recognition (MNIST)           ║")
    print("╚══════════════════════════════════════════════════════╝")
    train_model()
