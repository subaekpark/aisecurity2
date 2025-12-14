"""
Financial domain data loader for federated learning.
Uses credit card fraud detection or financial transaction data.
"""
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler, RobustScaler
from sklearn.model_selection import train_test_split
from typing import Tuple, List
import torch
from torch.utils.data import Dataset

from .data_loader import BaseDataset, DataLoader


class FinancialDataLoader(DataLoader):
    """Loader for financial domain datasets."""
    
    def __init__(self, data_path: str = None, num_samples: int = 284807,
                 num_features: int = 28, num_classes: int = 2):
        """
        Initialize financial data loader.
        
        Args:
            data_path: Path to credit card fraud dataset
            num_samples: Number of samples (default matches Kaggle dataset)
            num_features: Number of features (28 PCA features + amount + time)
            num_classes: 2 (fraud/not fraud)
        """
        self.data_path = data_path
        self.num_samples = num_samples
        self.num_features = num_features
        self.num_classes = num_classes
        self.scaler = RobustScaler()  # RobustScaler for financial data with outliers
    
    def load_data(self) -> Tuple[np.ndarray, np.ndarray]:
        """Load financial data."""
        import os
        
        # Try to load from default data path
        default_paths = [
            self.data_path,
            "src/datasets/data/financial/1_creditcard_2023.csv",
        ]
        
        for path in default_paths:
            if path and os.path.exists(path):
                try:
                    df = pd.read_csv(path)
                    return self._preprocess_real_data(df)
                except Exception as e:
                    print(f"Error loading {path}: {e}")
                    continue
        
        # Generate synthetic data if no real data found
        print("Real data not found, generating synthetic data...")
        return self._generate_synthetic_data()
    
    def _generate_synthetic_data(self) -> Tuple[np.ndarray, np.ndarray]:
        """Generate synthetic credit card transaction data."""
        np.random.seed(42)
        
        # Generate transaction features (PCA-transformed features)
        # Financial data typically has heavy-tailed distributions
        data = np.random.randn(self.num_samples, self.num_features)
        
        # Add some outliers (common in fraud detection)
        outlier_indices = np.random.choice(self.num_samples, size=int(0.01 * self.num_samples), replace=False)
        data[outlier_indices] *= 5
        
        # Generate labels (fraud detection: highly imbalanced)
        # Fraud rate: ~0.17% (typical for credit card fraud)
        fraud_rate = 0.0017
        num_fraud = int(self.num_samples * fraud_rate)
        
        labels = np.zeros(self.num_samples, dtype=np.int64)
        fraud_indices = np.random.choice(self.num_samples, size=num_fraud, replace=False)
        labels[fraud_indices] = 1
        
        # Fraud transactions have different feature distributions
        fraud_features = np.random.randn(num_fraud, self.num_features) * 2
        data[fraud_indices] = fraud_features
        
        # Normalize with RobustScaler (handles outliers better)
        data = self.scaler.fit_transform(data)
        
        return data.astype(np.float32), labels.astype(np.int64)
    
    def _preprocess_real_data(self, df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """Preprocess real credit card fraud data."""
        # Handle time and amount columns if present
        if 'Time' in df.columns:
            df = df.drop('Time', axis=1)
        if 'Amount' in df.columns:
            df['Amount'] = self.scaler.fit_transform(df[['Amount']])
        
        # Extract features and labels
        if 'Class' in df.columns:
            labels = df['Class'].values
            data = df.drop('Class', axis=1).values
        else:
            raise ValueError("Label column 'Class' not found in data")
        
        # Normalize features
        data = self.scaler.fit_transform(data)
        
        return data.astype(np.float32), labels.astype(np.int64)
    
    def preprocess(self, data: np.ndarray) -> np.ndarray:
        """Preprocess financial data."""
        if not hasattr(self.scaler, 'scale_'):
            data = self.scaler.fit_transform(data)
        else:
            data = self.scaler.transform(data)
        return data
    
    def split_for_federated(self, data: np.ndarray, labels: np.ndarray,
                          num_clients: int, iid: bool = True) -> List[Dataset]:
        """Split financial data for federated learning."""
        # For imbalanced data, use stratified split
        if iid:
            # Stratified IID split to maintain class distribution
            client_data_list = self._stratified_iid_split(data, labels, num_clients)
        else:
            client_data_list = self.non_iid_split(data, labels, num_clients, alpha=0.3)
        
        datasets = []
        for client_data, client_labels in client_data_list:
            datasets.append(BaseDataset(
                torch.FloatTensor(client_data),
                torch.LongTensor(client_labels)
            ))
        
        return datasets
    
    def _stratified_iid_split(self, data: np.ndarray, labels: np.ndarray,
                             num_clients: int) -> List[Tuple[np.ndarray, np.ndarray]]:
        """Stratified IID split maintaining class distribution."""
        from sklearn.model_selection import StratifiedShuffleSplit
        
        client_data = []
        sss = StratifiedShuffleSplit(n_splits=num_clients, test_size=1.0/num_clients, random_state=42)
        
        indices = np.arange(len(data))
        for train_idx, test_idx in sss.split(indices, labels):
            client_data.append((data[test_idx], labels[test_idx]))
        
        return client_data

