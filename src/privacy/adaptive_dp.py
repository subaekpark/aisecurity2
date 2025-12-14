"""
Adaptive Differential Privacy framework for federated learning.
"""
import torch
import torch.nn as nn
from typing import Dict, List, Tuple, Optional
import numpy as np
from opacus import PrivacyEngine
from opacus.validators import ModuleValidator

from .context_aware import ContextAwarePrivacyBudget, DataSensitivity


class AdaptiveDifferentialPrivacy:
    """Adaptive Differential Privacy framework with context-aware budget allocation."""
    
    def __init__(self, privacy_budget: ContextAwarePrivacyBudget,
                 max_grad_norm: float = 1.0, noise_multiplier: float = None):
        """
        Initialize adaptive DP framework.
        
        Args:
            privacy_budget: Context-aware privacy budget allocator
            max_grad_norm: Maximum gradient norm for clipping
            noise_multiplier: Noise multiplier (if None, computed from epsilon)
        """
        self.privacy_budget = privacy_budget
        self.max_grad_norm = max_grad_norm
        self.noise_multiplier = noise_multiplier
        self.privacy_engine = None
        
        # Track privacy spending
        self.privacy_spent = {
            'epsilon': 0.0,
            'delta': privacy_budget.delta
        }
    
    def apply_dp_to_model(self, model: nn.Module, sample_rate: float,
                         epsilon: float, delta: float = None) -> nn.Module:
        """
        Apply differential privacy to a model using Opacus.
        
        Args:
            model: PyTorch model
            sample_rate: Sampling rate (batch_size / dataset_size)
            epsilon: Privacy budget (ε)
            delta: Privacy parameter (δ), defaults to privacy_budget.delta
        
        Returns:
            Model with DP applied
        """
        if delta is None:
            delta = self.privacy_budget.delta
        
        # Validate model for DP
        if not ModuleValidator.is_valid(model):
            model = ModuleValidator.fix(model)
        
        # Initialize privacy engine
        self.privacy_engine = PrivacyEngine()
        
        # Compute noise multiplier from epsilon
        if self.noise_multiplier is None:
            # Approximate: epsilon ≈ sqrt(2 * log(1/delta)) / noise_multiplier
            # More accurate calculation using RDP
            self.noise_multiplier = self._compute_noise_multiplier(
                epsilon, delta, sample_rate
            )
        
        # Apply DP
        model, optimizer, data_loader = self.privacy_engine.make_private(
            module=model,
            optimizer=None,  # Will be set by client
            data_loader=None,  # Will be set by client
            noise_multiplier=self.noise_multiplier,
            max_grad_norm=self.max_grad_norm,
        )
        
        return model
    
    def add_noise_to_gradients(self, gradients: List[torch.Tensor],
                              epsilon: float, sensitivity: float = 1.0) -> List[torch.Tensor]:
        """
        Add calibrated noise to gradients for DP.
        
        Args:
            gradients: List of gradient tensors
            epsilon: Privacy budget
            sensitivity: Gradient sensitivity (L2 norm bound)
        
        Returns:
            Noisy gradients
        """
        # Compute noise scale
        noise_scale = sensitivity / epsilon
        
        noisy_gradients = []
        for grad in gradients:
            # Add Gaussian noise
            noise = torch.normal(0.0, noise_scale, size=grad.shape, device=grad.device)
            noisy_grad = grad + noise
            noisy_gradients.append(noisy_grad)
        
        return noisy_gradients
    
    def clip_gradients(self, model: nn.Module, max_norm: float = None) -> float:
        """
        Clip gradients to bound sensitivity.
        
        Args:
            model: PyTorch model
            max_norm: Maximum gradient norm (defaults to self.max_grad_norm)
        
        Returns:
            Actual gradient norm before clipping
        """
        if max_norm is None:
            max_norm = self.max_grad_norm
        
        # Compute total gradient norm
        total_norm = 0.0
        for param in model.parameters():
            if param.grad is not None:
                param_norm = param.grad.data.norm(2)
                total_norm += param_norm.item() ** 2
        total_norm = total_norm ** 0.5
        
        # Clip gradients
        torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm)
        
        return total_norm
    
    def _compute_noise_multiplier(self, epsilon: float, delta: float,
                                 sample_rate: float, num_steps: int = 1) -> float:
        """
        Compute noise multiplier from privacy budget.
        
        Uses approximate formula: epsilon ≈ sqrt(2 * log(1/delta)) / noise_multiplier
        More accurate methods use RDP (Rényi Differential Privacy).
        """
        # Simplified calculation
        # For more accuracy, use opacus.privacy_analysis
        from opacus.privacy_analysis import compute_rdp, get_privacy_spent
        
        # Approximate noise multiplier
        # epsilon = sqrt(2 * log(1.25/delta)) / noise_multiplier
        noise_mult = np.sqrt(2 * np.log(1.25 / delta)) / epsilon
        
        return noise_mult
    
    def get_privacy_spent(self) -> Dict[str, float]:
        """Get current privacy spending."""
        if self.privacy_engine:
            epsilon_spent, delta = self.privacy_engine.get_privacy_spent()
            return {'epsilon': epsilon_spent, 'delta': delta}
        return self.privacy_spent
    
    def allocate_round_budget(self, domain: str, round_num: int,
                            total_rounds: int, data_features: Dict = None) -> float:
        """
        Allocate privacy budget for a training round.
        
        Args:
            domain: Data domain
            round_num: Current round number
            total_rounds: Total number of rounds
            data_features: Optional data features
        
        Returns:
            Allocated epsilon value
        """
        return self.privacy_budget.allocate_budget(
            domain=domain,
            data_features=data_features,
            round_num=round_num,
            total_rounds=total_rounds
        )

