"""
Vision model for federated learning.
"""
import torch.nn as nn
from .simple_models import SimpleCNN

from .base_model import BaseModel


class VisionModel(SimpleCNN):
    """Vision model wrapper (uses SimpleCNN by default)."""
    
    def __init__(self, num_classes: int = 10, model_type: str = "simple_cnn"):
        """
        Initialize vision model.
        
        Args:
            num_classes: Number of classes
            model_type: Model architecture type
        """
        if model_type == "simple_cnn":
            super(VisionModel, self).__init__(num_classes=num_classes)
        else:
            raise ValueError(f"Unknown model type: {model_type}")

