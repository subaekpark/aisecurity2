"""
Base data loader interface for federated learning datasets.
"""
from abc import ABC, abstractmethod
from torch.utils.data import Dataset, DataLoader as TorchDataLoader
from typing import Tuple, List, Dict, Any
import numpy as np
import torch


class BaseDataset(Dataset):
    """Base dataset class for federated learning."""
    
    def __init__(self, data, labels):
        self.data = data
        self.labels = labels
    
    def __len__(self):
        return len(self.data)
    
    def __getitem__(self, idx):
        return self.data[idx], self.labels[idx]


class DataLoader(ABC):
    """Abstract base class for data loaders."""
    
    @abstractmethod
    def load_data(self) -> Tuple[Any, Any]:
        """Load and return (train_data, test_data)."""
        pass
    
    @abstractmethod
    def preprocess(self, data: Any) -> Any:
        """Preprocess the raw data."""
        pass
    
    @abstractmethod
    def split_for_federated(self, data: Any, num_clients: int, 
                          iid: bool = True) -> List[Dataset]:
        """Split data for federated learning clients."""
        pass
    
    def create_dataloader(self, dataset: Dataset, batch_size: int = 32,
                         shuffle: bool = True) -> TorchDataLoader:
        """Create PyTorch DataLoader from dataset."""
        return TorchDataLoader(
            dataset, 
            batch_size=batch_size, 
            shuffle=shuffle,
            num_workers=0,
            pin_memory=True
        )
    
    def iid_split(self, data: np.ndarray, labels: np.ndarray, 
                  num_clients: int) -> List[Tuple[np.ndarray, np.ndarray]]:
        """Split data in IID manner."""
        num_samples = len(data)
        samples_per_client = num_samples // num_clients
        
        client_data = []
        indices = np.random.permutation(num_samples)
        
        for i in range(num_clients):
            start_idx = i * samples_per_client
            end_idx = (i + 1) * samples_per_client if i < num_clients - 1 else num_samples
            client_indices = indices[start_idx:end_idx]
            client_data.append((data[client_indices], labels[client_indices]))
        
        return client_data
    
    def non_iid_split(self, data: np.ndarray, labels: np.ndarray,
                     num_clients: int, alpha: float = 0.5) -> List[Tuple[np.ndarray, np.ndarray]]:
        """Split data in non-IID manner using Dirichlet distribution."""
        num_classes = len(np.unique(labels))
        client_data = []
        
        # Create Dirichlet distribution for each class
        for client_id in range(num_clients):
            proportions = np.random.dirichlet([alpha] * num_classes)
            client_indices = []
            
            for class_id in range(num_classes):
                class_indices = np.where(labels == class_id)[0]
                num_samples = int(len(class_indices) * proportions[class_id])
                selected = np.random.choice(class_indices, num_samples, replace=False)
                client_indices.extend(selected)
            
            client_indices = np.array(client_indices)
            np.random.shuffle(client_indices)
            client_data.append((data[client_indices], labels[client_indices]))
        
        return client_data

