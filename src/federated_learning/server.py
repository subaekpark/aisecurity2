"""
Federated Learning Server implementation.
"""
import torch
import torch.nn as nn
from typing import List, Dict, Optional
import copy
from tqdm import tqdm

from .client import FederatedClient
from .aggregator import ModelAggregator


class FederatedServer:
    """Federated learning server that coordinates training."""
    
    def __init__(self, global_model: nn.Module, aggregator: ModelAggregator,
                 device: torch.device = None):
        """
        Initialize federated server.
        
        Args:
            global_model: Global model to be trained
            aggregator: Model aggregator for combining client updates
            device: Computing device
        """
        self.global_model = global_model
        self.aggregator = aggregator
        self.device = device if device else torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.global_model.to(self.device)
        
        self.training_history = {
            'round': [],
            'loss': [],
            'accuracy': [],
            'privacy_budget': []
        }
    
    def aggregate_updates(self, client_updates: List[Dict]) -> Dict:
        """
        Aggregate client model updates.
        
        Args:
            client_updates: List of client update dictionaries
        
        Returns:
            Aggregated model state dict
        """
        return self.aggregator.aggregate(client_updates)
    
    def update_global_model(self, aggregated_state: Dict):
        """Update global model with aggregated state."""
        self.global_model.load_state_dict(aggregated_state)
    
    def get_global_model_state(self) -> Dict:
        """Get current global model state."""
        return copy.deepcopy(self.global_model.state_dict())
    
    def evaluate_global_model(self, test_loader, criterion: nn.Module = None):
        """
        Evaluate global model on test data.
        
        Args:
            test_loader: DataLoader for test data
            criterion: Loss function
        
        Returns:
            Dictionary with evaluation metrics
        """
        if criterion is None:
            criterion = nn.CrossEntropyLoss()
        
        self.global_model.eval()
        test_loss = 0.0
        correct = 0
        total = 0
        
        with torch.no_grad():
            for data, target in test_loader:
                data, target = data.to(self.device), target.to(self.device)
                output = self.global_model(data)
                test_loss += criterion(output, target).item() * data.size(0)
                pred = output.argmax(dim=1)
                correct += pred.eq(target).sum().item()
                total += target.size(0)
        
        accuracy = 100.0 * correct / total
        avg_loss = test_loss / total
        
        return {
            'accuracy': accuracy,
            'loss': avg_loss,
            'correct': correct,
            'total': total
        }
    
    def train_federated(self, clients: List[FederatedClient], num_rounds: int,
                       test_loader = None, verbose: bool = True) -> Dict:
        """
        Run federated learning training.
        
        Args:
            clients: List of federated clients
            num_rounds: Number of communication rounds
            test_loader: Optional test data loader for evaluation
            verbose: Whether to print progress
        
        Returns:
            Training history dictionary
        """
        if verbose:
            pbar = tqdm(range(num_rounds), desc="Federated Training")
        else:
            pbar = range(num_rounds)
        
        for round_num in pbar:
            # Get global model state
            global_state = self.get_global_model_state()
            
            # Train clients locally
            client_updates = []
            for client in clients:
                update = client.train(global_model_state=global_state)
                client_updates.append(update)
            
            # Aggregate updates
            aggregated_state = self.aggregate_updates(client_updates)
            
            # Update global model
            self.update_global_model(aggregated_state)
            
            # Evaluate if test loader provided
            if test_loader:
                eval_results = self.evaluate_global_model(test_loader)
                self.training_history['round'].append(round_num + 1)
                self.training_history['loss'].append(eval_results['loss'])
                self.training_history['accuracy'].append(eval_results['accuracy'])
                
                if verbose:
                    pbar.set_postfix({
                        'acc': f"{eval_results['accuracy']:.2f}%",
                        'loss': f"{eval_results['loss']:.4f}"
                    })
        
        return self.training_history

