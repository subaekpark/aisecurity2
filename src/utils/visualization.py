"""
Visualization utilities for experiment results.
"""
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from typing import Dict, List
import os


def plot_training_history(history: Dict, save_path: str = None):
    """
    Plot training history.
    
    Args:
        history: Training history dictionary
        save_path: Path to save the plot
    """
    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    
    rounds = history.get('round', range(len(history.get('loss', []))))
    
    # Plot accuracy
    if 'accuracy' in history:
        axes[0].plot(rounds, history['accuracy'], 'b-', label='Accuracy')
        axes[0].set_xlabel('Round')
        axes[0].set_ylabel('Accuracy (%)')
        axes[0].set_title('Training Accuracy')
        axes[0].grid(True)
        axes[0].legend()
    
    # Plot loss
    if 'loss' in history:
        axes[1].plot(rounds, history['loss'], 'r-', label='Loss')
        axes[1].set_xlabel('Round')
        axes[1].set_ylabel('Loss')
        axes[1].set_title('Training Loss')
        axes[1].grid(True)
        axes[1].legend()
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Plot saved to {save_path}")
    else:
        plt.show()
    
    plt.close()


def plot_privacy_tradeoff(privacy_budgets: List[float], accuracies: List[float],
                         save_path: str = None):
    """
    Plot privacy-utility trade-off.
    
    Args:
        privacy_budgets: List of privacy budgets
        accuracies: List of accuracies
        save_path: Path to save the plot
    """
    plt.figure(figsize=(8, 6))
    plt.scatter(privacy_budgets, accuracies, alpha=0.6, s=100)
    plt.plot(privacy_budgets, accuracies, 'b--', alpha=0.3)
    
    plt.xlabel('Privacy Budget (ε)')
    plt.ylabel('Accuracy (%)')
    plt.title('Privacy-Utility Trade-off')
    plt.grid(True, alpha=0.3)
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Plot saved to {save_path}")
    else:
        plt.show()
    
    plt.close()


def plot_comparison(results: Dict[str, Dict], save_path: str = None):
    """
    Plot comparison across different methods or datasets.
    
    Args:
        results: Dictionary of results for different methods/datasets
        save_path: Path to save the plot
    """
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    
    methods = list(results.keys())
    accuracies = [results[m].get('final_accuracy', 0) for m in methods]
    privacy_budgets = [results[m].get('total_epsilon', 0) for m in methods]
    
    # Accuracy comparison
    axes[0].bar(methods, accuracies, alpha=0.7)
    axes[0].set_ylabel('Accuracy (%)')
    axes[0].set_title('Final Accuracy Comparison')
    axes[0].tick_params(axis='x', rotation=45)
    axes[0].grid(True, alpha=0.3, axis='y')
    
    # Privacy budget comparison
    axes[1].bar(methods, privacy_budgets, alpha=0.7, color='orange')
    axes[1].set_ylabel('Privacy Budget (ε)')
    axes[1].set_title('Privacy Budget Usage')
    axes[1].tick_params(axis='x', rotation=45)
    axes[1].grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Plot saved to {save_path}")
    else:
        plt.show()
    
    plt.close()

