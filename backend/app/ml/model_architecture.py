"""
Neural Network Architecture for Handwritten Digit Recognition
==============================================================
Defines a feedforward neural network trained on the MNIST dataset.
Architecture: Flatten -> Dense(128, ReLU) -> Dense(64, ReLU) -> Dense(10, Softmax)
"""

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
import numpy as np

# ---------------------
# Reproducibility Seeds
# ---------------------
SEED = 42
tf.random.set_seed(SEED)
np.random.seed(SEED)


def build_model(input_shape=(28, 28), num_classes=10):
    """
    Build and compile the digit recognition neural network.

    Architecture:
        1. Flatten layer  — reshapes 28×28 image into a 784-element vector
        2. Dense (128)    — first hidden layer with ReLU activation
        3. Dense (64)     — second hidden layer with ReLU activation
        4. Dense (10)     — output layer with Softmax (one neuron per digit)

    Args:
        input_shape: tuple, dimensions of input images (default 28×28)
        num_classes: int, number of output classes (digits 0-9 = 10)

    Returns:
        A compiled Keras Sequential model ready for training.
    """
    model = keras.Sequential([
        # Flatten the 2D image into a 1D vector of 784 features
        layers.Flatten(input_shape=input_shape, name='flatten'),

        # First hidden layer: 128 neurons, ReLU activation
        layers.Dense(128, activation='relu', name='dense_128'),

        # Second hidden layer: 64 neurons, ReLU activation
        layers.Dense(64, activation='relu', name='dense_64'),

        # Output layer: 10 neurons (one per digit), Softmax for probabilities
        layers.Dense(num_classes, activation='softmax', name='output'),
    ], name='digit_recognition_model')

    # Compile the model
    model.compile(
        optimizer='adam',                       # Adam optimizer (adaptive learning rate)
        loss='categorical_crossentropy',        # For one-hot encoded labels
        metrics=['accuracy']                    # Track accuracy during training
    )

    return model


def get_model_info(model):
    """
    Extract detailed model information for the API.

    Returns a dictionary with architecture details, layer info,
    parameter counts, and training configuration.
    """
    layers_info = []
    for layer in model.layers:
        if hasattr(layer, 'output_shape'):
            out_shape = str(layer.output_shape)
        elif hasattr(layer, 'output') and hasattr(layer.output, 'shape'):
            out_shape = str(tuple(layer.output.shape))
        else:
            out_shape = 'N/A'

        info = {
            'name': layer.name,
            'type': layer.__class__.__name__,
            'output_shape': out_shape,
            'parameters': layer.count_params(),
        }
        # Include activation function name if the layer has one
        if hasattr(layer, 'activation'):
            activation = layer.activation
            info['activation'] = (
                activation.__name__ if hasattr(activation, '__name__')
                else str(activation)
            )
        layers_info.append(info)

    return {
        'model_name': model.name,
        'architecture_type': 'Feedforward Neural Network',
        'dataset': 'MNIST',
        'input_shape': '28 x 28 (grayscale)',
        'num_classes': 10,
        'total_parameters': model.count_params(),
        'optimizer': 'Adam',
        'loss_function': 'Categorical Cross-Entropy',
        'metric': 'Accuracy',
        'layers': layers_info,
    }
