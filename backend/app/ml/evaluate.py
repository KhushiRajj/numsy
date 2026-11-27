"""
Model Evaluation Module
========================
Generates confusion matrix, classification report, training graphs,
and saves all metrics to JSON for the frontend to display.
"""

import json
import os
from datetime import datetime

import matplotlib
matplotlib.use('Agg')  # Non-interactive backend (no GUI window needed)
import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import confusion_matrix, classification_report


def evaluate_model(model, x_test, y_test, history, results_dir):
    """
    Evaluate the trained model and save all results.

    Args:
        model: Trained Keras model
        x_test: Test images (normalized, shape: (N, 28, 28))
        y_test: Test labels (one-hot encoded, shape: (N, 10))
        history: Keras History object from model.fit()
        results_dir: Path to save results (plots, metrics JSON)

    Returns:
        Dictionary containing all evaluation metrics.
    """
    os.makedirs(results_dir, exist_ok=True)

    # -------------------------------------------------------
    # 1. Evaluate on test set
    # -------------------------------------------------------
    test_loss, test_accuracy = model.evaluate(x_test, y_test, verbose=0)
    print(f"  Test Accuracy : {test_accuracy:.4f}")
    print(f"  Test Loss     : {test_loss:.4f}")

    # -------------------------------------------------------
    # 2. Generate predictions for detailed metrics
    # -------------------------------------------------------
    y_pred_probs = model.predict(x_test, verbose=0)
    y_pred = np.argmax(y_pred_probs, axis=1)        # Predicted class indices
    y_true = np.argmax(y_test, axis=1)               # True class indices

    # -------------------------------------------------------
    # 3. Confusion Matrix
    # -------------------------------------------------------
    cm = confusion_matrix(y_true, y_pred)
    _plot_confusion_matrix(cm, results_dir)

    # -------------------------------------------------------
    # 4. Classification Report (per-class precision, recall, f1)
    # -------------------------------------------------------
    report = classification_report(y_true, y_pred, output_dict=True)

    # -------------------------------------------------------
    # 5. Per-class accuracy from confusion matrix diagonal
    # -------------------------------------------------------
    per_class_accuracy = {}
    for i in range(10):
        total = cm[i].sum()
        correct = cm[i][i]
        per_class_accuracy[str(i)] = round(correct / total, 4) if total > 0 else 0.0

    # -------------------------------------------------------
    # 6. Training history plots
    # -------------------------------------------------------
    _plot_training_history(history, results_dir)

    # -------------------------------------------------------
    # 7. Compile all metrics
    # -------------------------------------------------------
    hist = history.history
    metrics = {
        'training_accuracy': round(float(hist['accuracy'][-1]), 4),
        'validation_accuracy': round(float(hist['val_accuracy'][-1]), 4),
        'test_accuracy': round(float(test_accuracy), 4),
        'training_loss': round(float(hist['loss'][-1]), 4),
        'validation_loss': round(float(hist['val_loss'][-1]), 4),
        'test_loss': round(float(test_loss), 4),
        'epochs_trained': len(hist['accuracy']),
        'per_class_accuracy': per_class_accuracy,
        'classification_report': _clean_report(report),
        'confusion_matrix': cm.tolist(),
        'training_date': datetime.now().isoformat(),
        'available': True,
    }

    # -------------------------------------------------------
    # 8. Save metrics to JSON
    # -------------------------------------------------------
    metrics_path = os.path.join(results_dir, 'metrics.json')
    with open(metrics_path, 'w') as f:
        json.dump(metrics, f, indent=2)
    print(f"  Metrics saved to {metrics_path}")

    return metrics


# =====================================================================
# Private helper functions
# =====================================================================

def _plot_confusion_matrix(cm, results_dir):
    """Generate and save a confusion matrix heatmap."""
    fig, ax = plt.subplots(figsize=(8, 6))
    im = ax.imshow(cm, interpolation='nearest', cmap=plt.cm.Blues)
    ax.figure.colorbar(im, ax=ax)

    # Tick labels for digits 0-9
    classes = [str(i) for i in range(10)]
    ax.set(
        xticks=np.arange(len(classes)),
        yticks=np.arange(len(classes)),
        xticklabels=classes,
        yticklabels=classes,
        xlabel='Predicted Digit',
        ylabel='True Digit',
        title='Confusion Matrix',
    )

    # Print counts inside each cell
    thresh = cm.max() / 2.0
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            ax.text(j, i, format(cm[i, j], 'd'),
                    ha='center', va='center',
                    color='white' if cm[i, j] > thresh else 'black',
                    fontsize=8)

    fig.tight_layout()
    path = os.path.join(results_dir, 'confusion_matrix.png')
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"  Confusion matrix saved to {path}")


def _plot_training_history(history, results_dir):
    """Generate and save training/validation accuracy and loss plots."""
    hist = history.history
    epochs = range(1, len(hist['accuracy']) + 1)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))

    # --- Accuracy subplot ---
    ax1.plot(epochs, hist['accuracy'], 'b-o', label='Training', markersize=3)
    ax1.plot(epochs, hist['val_accuracy'], 'r-o', label='Validation', markersize=3)
    ax1.set_title('Model Accuracy')
    ax1.set_xlabel('Epoch')
    ax1.set_ylabel('Accuracy')
    ax1.legend()
    ax1.grid(True, alpha=0.3)

    # --- Loss subplot ---
    ax2.plot(epochs, hist['loss'], 'b-o', label='Training', markersize=3)
    ax2.plot(epochs, hist['val_loss'], 'r-o', label='Validation', markersize=3)
    ax2.set_title('Model Loss')
    ax2.set_xlabel('Epoch')
    ax2.set_ylabel('Loss')
    ax2.legend()
    ax2.grid(True, alpha=0.3)

    fig.tight_layout()
    path = os.path.join(results_dir, 'training_history.png')
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"  Training history plot saved to {path}")


def _clean_report(report):
    """Convert classification report dict to a JSON-serializable format."""
    cleaned = {}
    for key, value in report.items():
        if isinstance(value, dict):
            cleaned[key] = {k: round(float(v), 4) for k, v in value.items()}
        else:
            cleaned[key] = round(float(value), 4)
    return cleaned
