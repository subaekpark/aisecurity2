"""
Federated Learning Client implementation.
"""
import torch
import torch.nn as nn
from torch.utils.data import DataLoader
from typing import Dict, List, Tuple
import copy
import numpy as np


class FederatedClient:
    """Federated learning client that trains on local data."""
    
    def __init__(self, client_id: int, model: nn.Module, train_loader: DataLoader,
                 device: torch.device = None, learning_rate: float = 0.01,
                 local_epochs: int = 5):
        """
        Initialize federated client.
        
        Args:
            client_id: Unique client identifier
            model: Neural network model
            train_loader: DataLoader for training data
            device: Computing device (CPU/GPU)
            learning_rate: Learning rate for local training
            local_epochs: Number of local training epochs
        """
        self.client_id = client_id
        self.model = model
        self.train_loader = train_loader
        self.device = device if device else torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.learning_rate = learning_rate
        self.local_epochs = local_epochs
        
        self.model.to(self.device)
        self.optimizer = torch.optim.SGD(self.model.parameters(), lr=learning_rate)
        self.criterion = nn.CrossEntropyLoss()
    
    def train(self, global_model_state: Dict = None) -> Dict:
        """
        Train the model on local data.
        
        Args:
            global_model_state: Global model state dict to initialize from
        
        Returns:
            Dictionary containing:
                - model_state: Updated model state dict
                - num_samples: Number of training samples
                - loss: Average training loss
        """
        # Load global model if provided
        if global_model_state:
            self.model.load_state_dict(global_model_state)
        
        self.model.train()
        total_loss = 0.0
        num_samples = 0
        
        for epoch in range(self.local_epochs):
            epoch_loss = 0.0
            epoch_samples = 0
            
            for batch_idx, (data, target) in enumerate(self.train_loader):
                data, target = data.to(self.device), target.to(self.device)
                
                self.optimizer.zero_grad()
                output = self.model(data)
                loss = self.criterion(output, target)
                loss.backward()
                self.optimizer.step()
                
                epoch_loss += loss.item() * data.size(0)
                epoch_samples += data.size(0)
            
            total_loss += epoch_loss
            num_samples = epoch_samples
        
        avg_loss = total_loss / (num_samples * self.local_epochs)
        
        return {
            'model_state': copy.deepcopy(self.model.state_dict()),
            'num_samples': num_samples,
            'loss': avg_loss,
            'client_id': self.client_id
        }
    
    def evaluate(self, test_loader: DataLoader) -> Dict:
        """
        Evaluate the model on test data.
        
        Args:
            test_loader: DataLoader for test data
        
        Returns:
            Dictionary with evaluation metrics
        """
        self.model.eval()
        test_loss = 0.0
        correct = 0
        total = 0
        
        with torch.no_grad():
            for data, target in test_loader:
                data, target = data.to(self.device), target.to(self.device)
                output = self.model(data)
                test_loss += self.criterion(output, target).item() * data.size(0)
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
    
    def get_model_state(self) -> Dict:
        """Get current model state dict."""
        return copy.deepcopy(self.model.state_dict())

