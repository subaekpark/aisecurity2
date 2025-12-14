"""
Evaluation metrics for federated learning experiments.
"""
import numpy as np
from typing import Dict, List
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix


def compute_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
    """
    Compute classification metrics.
    
    Args:
        y_true: True labels
        y_pred: Predicted labels
    
    Returns:
        Dictionary of metrics
    """
    accuracy = accuracy_score(y_true, y_pred)
    precision = precision_score(y_true, y_pred, average='weighted', zero_division=0)
    recall = recall_score(y_true, y_pred, average='weighted', zero_division=0)
    f1 = f1_score(y_true, y_pred, average='weighted', zero_division=0)
    
    cm = confusion_matrix(y_true, y_pred)
    
    return {
        'accuracy': accuracy,
        'precision': precision,
        'recall': recall,
        'f1_score': f1,
        'confusion_matrix': cm.tolist()
    }


def compute_privacy_utility_tradeoff(privacy_budgets: List[float],
                                    accuracies: List[float]) -> Dict[str, float]:
    """
    Compute privacy-utility trade-off metrics.
    
    Args:
        privacy_budgets: List of privacy budgets (epsilon values)
        accuracies: List of corresponding accuracies
    
    Returns:
        Dictionary with trade-off metrics
    """
    if len(privacy_budgets) < 2:
        return {}
    
    # Compute correlation
    correlation = np.corrcoef(privacy_budgets, accuracies)[0, 1]
    
    # Compute efficiency (accuracy per unit privacy)
    efficiency = np.array(accuracies) / (np.array(privacy_budgets) + 1e-10)
    avg_efficiency = np.mean(efficiency)
    
    return {
        'privacy_utility_correlation': correlation,
        'average_efficiency': avg_efficiency,
        'max_accuracy': max(accuracies),
        'min_epsilon': min(privacy_budgets),
        'max_epsilon': max(privacy_budgets)
    }

