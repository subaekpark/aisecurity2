"""
Model aggregation with Byzantine robustness for federated learning.
"""
import torch
import torch.nn as nn
from typing import List, Dict, Tuple
import numpy as np
from collections import Counter


class ModelAggregator:
    """Aggregates client model updates with Byzantine robustness."""
    
    def __init__(self, aggregation_method: str = 'fedavg', 
                 byzantine_robust: bool = True,
                 byzantine_threshold: float = 0.1):
        """
        Initialize model aggregator.
        
        Args:
            aggregation_method: Aggregation method ('fedavg', 'median', 'krum', 'trimmed_mean')
            byzantine_robust: Whether to use Byzantine-robust aggregation
            byzantine_threshold: Threshold for detecting Byzantine clients
        """
        self.aggregation_method = aggregation_method
        self.byzantine_robust = byzantine_robust
        self.byzantine_threshold = byzantine_threshold
    
    def aggregate(self, client_updates: List[Dict], 
                  sample_sizes: List[int] = None) -> Dict:
        """
        Aggregate client model updates.
        
        Args:
            client_updates: List of client update dictionaries with 'model_state' and 'num_samples'
            sample_sizes: Optional list of sample sizes (if not in client_updates)
        
        Returns:
            Aggregated model state dict
        """
        if not client_updates:
            raise ValueError("No client updates to aggregate")
        
        # Extract model states and sample sizes
        model_states = [update['model_state'] for update in client_updates]
        if sample_sizes is None:
            sample_sizes = [update.get('num_samples', 1) for update in client_updates]
        
        # Filter out Byzantine clients if robust aggregation is enabled
        if self.byzantine_robust and len(model_states) > 2:
            model_states, sample_sizes = self._filter_byzantine(model_states, sample_sizes)
        
        # Aggregate based on method
        if self.aggregation_method == 'fedavg':
            return self._fedavg(model_states, sample_sizes)
        elif self.aggregation_method == 'median':
            return self._median(model_states)
        elif self.aggregation_method == 'krum':
            return self._krum(model_states, sample_sizes)
        elif self.aggregation_method == 'trimmed_mean':
            return self._trimmed_mean(model_states, sample_sizes)
        else:
            raise ValueError(f"Unknown aggregation method: {self.aggregation_method}")
    
    def _fedavg(self, model_states: List[Dict], sample_sizes: List[int]) -> Dict:
        """Federated Averaging (FedAvg)."""
        total_samples = sum(sample_sizes)
        aggregated_state = {}
        
        # Get all parameter names
        param_names = model_states[0].keys()
        
        for param_name in param_names:
            # Weighted average based on sample sizes
            weighted_sum = None
            for i, state in enumerate(model_states):
                param = state[param_name]
                weight = sample_sizes[i] / total_samples
                
                if weighted_sum is None:
                    weighted_sum = param * weight
                else:
                    weighted_sum += param * weight
            
            aggregated_state[param_name] = weighted_sum
        
        return aggregated_state
    
    def _median(self, model_states: List[Dict]) -> Dict:
        """Coordinate-wise median aggregation."""
        aggregated_state = {}
        param_names = model_states[0].keys()
        
        for param_name in param_names:
            # Stack all parameters
            params = torch.stack([state[param_name] for state in model_states])
            # Compute median along client dimension
            median_params, _ = torch.median(params, dim=0)
            aggregated_state[param_name] = median_params
        
        return aggregated_state
    
    def _krum(self, model_states: List[Dict], sample_sizes: List[int], 
              f: int = None) -> Dict:
        """Krum aggregation (Byzantine-robust)."""
        if f is None:
            f = max(1, len(model_states) // 4)  # Assume up to 25% Byzantine
        
        # Compute pairwise distances
        param_names = model_states[0].keys()
        distances = []
        
        for i, state_i in enumerate(model_states):
            dists = []
            for j, state_j in enumerate(model_states):
                if i != j:
                    dist = 0.0
                    for param_name in param_names:
                        diff = state_i[param_name] - state_j[param_name]
                        dist += torch.norm(diff).item() ** 2
                    dists.append(np.sqrt(dist))
            
            # Keep n-f-2 smallest distances
            dists.sort()
            score = sum(dists[:len(model_states) - f - 2])
            distances.append((score, i))
        
        # Select client with minimum score
        distances.sort()
        selected_idx = distances[0][1]
        
        return model_states[selected_idx]
    
    def _trimmed_mean(self, model_states: List[Dict], sample_sizes: List[int],
                     trim_ratio: float = 0.1) -> Dict:
        """Trimmed mean aggregation (Byzantine-robust)."""
        trim_count = max(1, int(len(model_states) * trim_ratio))
        
        aggregated_state = {}
        param_names = model_states[0].keys()
        
        for param_name in param_names:
            # Stack all parameters
            params = torch.stack([state[param_name] for state in model_states])
            
            # Trim extreme values and compute mean
            sorted_params, _ = torch.sort(params, dim=0)
            trimmed_params = sorted_params[trim_count:-trim_count] if trim_count > 0 else sorted_params
            mean_params = torch.mean(trimmed_params, dim=0)
            
            aggregated_state[param_name] = mean_params
        
        return aggregated_state
    
    def _filter_byzantine(self, model_states: List[Dict], 
                         sample_sizes: List[int]) -> Tuple[List[Dict], List[int]]:
        """Filter out potential Byzantine clients."""
        if len(model_states) <= 2:
            return model_states, sample_sizes
        
        # Compute distances from median
        param_names = model_states[0].keys()
        distances = []
        
        # Compute median model
        median_state = self._median(model_states)
        
        for i, state in enumerate(model_states):
            dist = 0.0
            for param_name in param_names:
                diff = state[param_name] - median_state[param_name]
                dist += torch.norm(diff).item() ** 2
            distances.append((np.sqrt(dist), i))
        
        # Filter out outliers (top threshold% most distant)
        distances.sort(reverse=True)
        num_to_remove = max(1, int(len(model_states) * self.byzantine_threshold))
        
        removed_indices = set([dist[1] for dist in distances[:num_to_remove]])
        
        filtered_states = [state for i, state in enumerate(model_states) if i not in removed_indices]
        filtered_sizes = [size for i, size in enumerate(sample_sizes) if i not in removed_indices]
        
        return filtered_states, filtered_sizes

