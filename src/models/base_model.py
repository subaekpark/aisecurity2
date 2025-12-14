"""
Base model interface for federated learning.
"""
import torch.nn as nn
from abc import ABC, abstractmethod


class BaseModel(nn.Module, ABC):
    """Abstract base class for federated learning models."""
    
    @abstractmethod
    def forward(self, x):
        """Forward pass."""
        pass
    
    def get_num_parameters(self) -> int:
        """Get total number of trainable parameters."""
        return sum(p.numel() for p in self.parameters() if p.requires_grad)

