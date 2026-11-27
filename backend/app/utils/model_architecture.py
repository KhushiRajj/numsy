"""Utility to extract model architecture information."""

import logging

logger = logging.getLogger(__name__)


def get_model_info(model) -> dict:
    """
    Extract architecture and parameter information from a Keras model.

    Args:
        model: A loaded Keras model instance.

    Returns:
        dict with model architecture details.
    """
    try:
        total_params = model.count_params()

        # Build layer information
        layers = []
        for layer in model.layers:
            layer_info = {
                "name": layer.name,
                "type": layer.__class__.__name__,
                "output_shape": _get_output_shape(layer),
                "params": layer.count_params(),
            }
            layers.append(layer_info)

        # Get input shape
        try:
            input_shape = model.input_shape
        except AttributeError:
            input_shape = None

        # Get output shape
        try:
            output_shape = model.output_shape
        except AttributeError:
            output_shape = None

        return {
            "model_loaded": True,
            "total_parameters": total_params,
            "total_layers": len(model.layers),
            "input_shape": str(input_shape),
            "output_shape": str(output_shape),
            "layers": layers,
        }

    except Exception as e:
        logger.warning(f"Error extracting model info: {e}")
        return {
            "model_loaded": True,
            "error": f"Could not extract full model info: {e}",
        }


def _get_output_shape(layer) -> str:
    """Safely get the output shape of a layer as a string."""
    try:
        return str(layer.output_shape)
    except (AttributeError, RuntimeError):
        return "unknown"
