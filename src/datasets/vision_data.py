"""
Vision domain data loader for federated learning.
Uses CIFAR-10 or other image classification datasets.
"""
import numpy as np
import torch
from torch.utils.data import Dataset
from torchvision import datasets, transforms
from typing import Tuple, List

from .data_loader import BaseDataset, DataLoader


class VisionDataLoader(DataLoader):
    """Loader for vision domain datasets."""
    
    def __init__(self, dataset_name: str = "CIFAR10", data_path: str = "./data",
                 num_classes: int = 10):
        """
        Initialize vision data loader.
        
        Args:
            dataset_name: Name of the dataset ('CIFAR10', 'CIFAR100', 'MNIST')
            data_path: Path to store/download dataset
            num_classes: Number of classes
        """
        self.dataset_name = dataset_name
        self.data_path = data_path
        self.num_classes = num_classes
        
        # Define transforms
        self.train_transform = transforms.Compose([
            transforms.RandomHorizontalFlip(),
            transforms.RandomCrop(32, padding=4),
            transforms.ToTensor(),
            transforms.Normalize((0.4914, 0.4822, 0.4465), (0.2023, 0.1994, 0.2010))
        ])
        
        self.test_transform = transforms.Compose([
            transforms.ToTensor(),
            transforms.Normalize((0.4914, 0.4822, 0.4465), (0.2023, 0.1994, 0.2010))
        ])
    
    def load_data(self) -> Tuple[Dataset, Dataset]:
        """Load vision dataset."""
        import os
        
        # Try to load from local CIFAR-10 data
        local_cifar_paths = [
            "src/datasets/data/vision/cifar-10-batches-py",
            "src/datasets/cifar-10-python/cifar-10-batches-py",
        ]
        
        for local_path in local_cifar_paths:
            if os.path.exists(local_path):
                try:
                    # Use custom CIFAR-10 loader for local data
                    return self._load_local_cifar10(local_path)
                except Exception as e:
                    print(f"Error loading from {local_path}: {e}")
                    continue
        
        # Fall back to torchvision download
        if self.dataset_name == "CIFAR10":
            train_dataset = datasets.CIFAR10(
                root=self.data_path,
                train=True,
                download=True,
                transform=self.train_transform
            )
            test_dataset = datasets.CIFAR10(
                root=self.data_path,
                train=False,
                download=True,
                transform=self.test_transform
            )
        elif self.dataset_name == "CIFAR100":
            train_dataset = datasets.CIFAR100(
                root=self.data_path,
                train=True,
                download=True,
                transform=self.train_transform
            )
            test_dataset = datasets.CIFAR100(
                root=self.data_path,
                train=False,
                download=True,
                transform=self.test_transform
            )
        elif self.dataset_name == "MNIST":
            train_dataset = datasets.MNIST(
                root=self.data_path,
                train=True,
                download=True,
                transform=transforms.ToTensor()
            )
            test_dataset = datasets.MNIST(
                root=self.data_path,
                train=False,
                download=True,
                transform=transforms.ToTensor()
            )
        else:
            raise ValueError(f"Unsupported dataset: {self.dataset_name}")
        
        return train_dataset, test_dataset
    
    def _load_local_cifar10(self, data_path: str) -> Tuple[Dataset, Dataset]:
        """Load CIFAR-10 from local pickle files."""
        import pickle
        import os
        
        def unpickle(file):
            with open(file, 'rb') as fo:
                dict = pickle.load(fo, encoding='bytes')
            return dict
        
        # Load training data
        train_data = []
        train_labels = []
        
        for i in range(1, 6):
            batch_file = os.path.join(data_path, f'data_batch_{i}')
            if os.path.exists(batch_file):
                batch_dict = unpickle(batch_file)
                train_data.append(batch_dict[b'data'])
                train_labels.extend(batch_dict[b'labels'])
        
        train_data = np.vstack(train_data).reshape(-1, 3, 32, 32).transpose(0, 2, 3, 1)
        train_labels = np.array(train_labels)
        
        # Load test data
        test_file = os.path.join(data_path, 'test_batch')
        test_dict = unpickle(test_file)
        test_data = test_dict[b'data'].reshape(-1, 3, 32, 32).transpose(0, 2, 3, 1)
        test_labels = np.array(test_dict[b'labels'])
        
        # Convert to PIL Images and apply transforms
        from PIL import Image
        
        class CIFAR10Dataset(Dataset):
            def __init__(self, data, labels, transform):
                self.data = data
                self.labels = labels
                self.transform = transform
            
            def __len__(self):
                return len(self.data)
            
            def __getitem__(self, idx):
                img = Image.fromarray(self.data[idx])
                label = self.labels[idx]
                
                if self.transform:
                    img = self.transform(img)
                
                return img, label
        
        train_dataset = CIFAR10Dataset(train_data, train_labels, self.train_transform)
        test_dataset = CIFAR10Dataset(test_data, test_labels, self.test_transform)
        
        return train_dataset, test_dataset
    
    def preprocess(self, data: torch.Tensor) -> torch.Tensor:
        """Preprocess vision data (already done in transforms)."""
        return data
    
    def split_for_federated(self, dataset: Dataset, labels: np.ndarray = None,
                          num_clients: int = 10, iid: bool = True) -> List[Dataset]:
        """Split vision dataset for federated learning."""
        # Extract labels from dataset if not provided
        if labels is None:
            labels = np.array([dataset[i][1] for i in range(len(dataset))])
        
        # Get indices for splitting
        indices = np.arange(len(dataset))
        
        if iid:
            # IID split
            num_samples = len(indices)
            samples_per_client = num_samples // num_clients
            np.random.shuffle(indices)
            
            client_indices_list = []
            for i in range(num_clients):
                start_idx = i * samples_per_client
                end_idx = (i + 1) * samples_per_client if i < num_clients - 1 else num_samples
                client_indices_list.append(indices[start_idx:end_idx])
        else:
            # Non-IID split using Dirichlet distribution
            num_classes = len(np.unique(labels))
            client_indices_list = []
            
            for client_id in range(num_clients):
                proportions = np.random.dirichlet([0.3] * num_classes)
                client_indices = []
                
                for class_id in range(num_classes):
                    class_indices = np.where(labels == class_id)[0]
                    num_samples = int(len(class_indices) * proportions[class_id])
                    selected = np.random.choice(class_indices, num_samples, replace=False)
                    client_indices.extend(selected)
                
                client_indices = np.array(client_indices)
                np.random.shuffle(client_indices)
                client_indices_list.append(client_indices)
        
        # Create datasets for each client
        datasets = []
        for client_indices in client_indices_list:
            # Create custom dataset
            class ClientDataset(Dataset):
                def __init__(self, parent_dataset, indices):
                    self.parent_dataset = parent_dataset
                    self.indices = indices
                
                def __len__(self):
                    return len(self.indices)
                
                def __getitem__(self, idx):
                    return self.parent_dataset[self.indices[idx]]
            
            datasets.append(ClientDataset(dataset, client_indices))
        
        return datasets

