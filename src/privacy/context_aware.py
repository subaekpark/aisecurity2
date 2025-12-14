"""
Context-aware privacy budget allocation for adaptive differential privacy.
"""
import numpy as np
from typing import Dict, List, Tuple
from enum import Enum


class DataSensitivity(Enum):
    """Data sensitivity levels."""
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    VERY_HIGH = 4


class ContextAwarePrivacyBudget:
    """Context-aware privacy budget allocation based on data sensitivity."""
    
    def __init__(self, base_epsilon: float = 1.0, delta: float = 1e-5,
                 sensitivity_thresholds: Dict[str, float] = None):
        """
        Initialize context-aware privacy budget allocator.
        
        Args:
            base_epsilon: Base privacy budget (ε)
            delta: Privacy parameter (δ)
            sensitivity_thresholds: Thresholds for different sensitivity levels
        """
        self.base_epsilon = base_epsilon
        self.delta = delta
        self.total_epsilon_used = 0.0
        
        # Default sensitivity thresholds
        if sensitivity_thresholds is None:
            self.sensitivity_thresholds = {
                'medical': 0.8,      # High sensitivity
                'financial': 0.7,    # High sensitivity
                'nlp': 0.5,          # Medium sensitivity
                'vision': 0.3,       # Lower sensitivity
            }
        else:
            self.sensitivity_thresholds = sensitivity_thresholds
    
    def allocate_budget(self, domain: str, data_features: Dict = None,
                       round_num: int = 0, total_rounds: int = 100) -> float:
        """
        Allocate privacy budget based on context.
        
        Args:
            domain: Data domain ('medical', 'financial', 'nlp', 'vision')
            data_features: Optional features about the data (e.g., class distribution)
            round_num: Current round number
            total_rounds: Total number of rounds
        
        Returns:
            Allocated epsilon value
        """
        # Base allocation from domain sensitivity
        base_allocation = self.sensitivity_thresholds.get(domain, 0.5)
        
        # Adaptive allocation based on training progress
        # Early rounds: more privacy budget, later rounds: less
        progress_factor = 1.0 - (round_num / total_rounds) * 0.3
        
        # Adjust based on data features if provided
        feature_factor = 1.0
        if data_features:
            # If data is imbalanced, allocate more budget
            if 'class_imbalance' in data_features:
                imbalance = data_features['class_imbalance']
                feature_factor = 1.0 + imbalance * 0.2
            
            # If data has high variance, allocate more budget
            if 'data_variance' in data_features:
                variance = data_features['data_variance']
                feature_factor *= (1.0 + variance * 0.1)
        
        # Calculate allocated epsilon
        allocated_epsilon = self.base_epsilon * base_allocation * progress_factor * feature_factor
        
        # Ensure we don't exceed total budget
        remaining_budget = self.base_epsilon - self.total_epsilon_used
        allocated_epsilon = min(allocated_epsilon, remaining_budget * 0.1)  # Use max 10% per round
        
        self.total_epsilon_used += allocated_epsilon
        
        return allocated_epsilon
    
    def get_sensitivity_level(self, domain: str) -> DataSensitivity:
        """Get sensitivity level for a domain."""
        threshold = self.sensitivity_thresholds.get(domain, 0.5)
        
        if threshold >= 0.7:
            return DataSensitivity.VERY_HIGH
        elif threshold >= 0.5:
            return DataSensitivity.HIGH
        elif threshold >= 0.3:
            return DataSensitivity.MEDIUM
        else:
            return DataSensitivity.LOW
    
    def reset_budget(self):
        """Reset the used privacy budget."""
        self.total_epsilon_used = 0.0

