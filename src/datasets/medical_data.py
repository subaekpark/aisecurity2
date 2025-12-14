"""
Medical domain data loader for federated learning.
Uses MIMIC-III style clinical data or synthetic equivalent.
"""
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
from typing import Tuple, List
import torch
from torch.utils.data import Dataset

from .data_loader import BaseDataset, DataLoader


class MedicalDataLoader(DataLoader):
    """Loader for medical domain datasets."""
    
    def __init__(self, data_path: str = None, num_samples: int = 10000, 
                 num_features: int = 50, num_classes: int = 5):
        """
        Initialize medical data loader.
        
        Args:
            data_path: Path to real MIMIC-III data (if available)
            num_samples: Number of samples to generate (if synthetic)
            num_features: Number of clinical features
            num_classes: Number of diagnosis classes
        """
        self.data_path = data_path
        self.num_samples = num_samples
        self.num_features = num_features
        self.num_classes = num_classes
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()
    
    def load_data(self) -> Tuple[np.ndarray, np.ndarray]:
        """Load medical data (synthetic if real data not available)."""
        # Try to load from default data path
        import os
        from pathlib import Path
        
        # Check for data in src/datasets/data/medical/
        default_paths = [
            self.data_path,
            "src/datasets/data/medical/1_diabetes.csv",
            "src/datasets/data/medical/2_1wdbc.data",
        ]
        
        for path in default_paths:
            if path and os.path.exists(path):
                try:
                    if path.endswith('.data'):
                        # Load WDBC data (space-separated)
                        return self._load_wdbc_data(path)
                    else:
                        # Load CSV data (diabetes)
                        df = pd.read_csv(path)
                        return self._preprocess_real_data(df)
                except Exception as e:
                    print(f"Error loading {path}: {e}")
                    continue
        
        # Generate synthetic medical data if no real data found
        print("Real data not found, generating synthetic data...")
        return self._generate_synthetic_data()
    
    def _load_wdbc_data(self, data_path: str) -> Tuple[np.ndarray, np.ndarray]:
        """Load Wisconsin Diagnostic Breast Cancer (WDBC) data."""
        # WDBC format: ID, diagnosis (M/B), then 30 features
        data = []
        labels = []
        
        with open(data_path, 'r') as f:
            for line in f:
                parts = line.strip().split(',')
                if len(parts) < 32:
                    continue
                
                # First column is ID, second is diagnosis (M=1, B=0)
                diagnosis = parts[1]
                label = 1 if diagnosis == 'M' else 0
                
                # Features are columns 2-31
                features = [float(x) for x in parts[2:32]]
                data.append(features)
                labels.append(label)
        
        data = np.array(data)
        labels = np.array(labels)
        
        # Normalize
        data = self.scaler.fit_transform(data)
        
        return data.astype(np.float32), labels.astype(np.int64)
    
    def _generate_synthetic_data(self) -> Tuple[np.ndarray, np.ndarray]:
        """Generate synthetic medical data with realistic characteristics."""
        np.random.seed(42)
        
        # Generate features (vital signs, lab values, demographics)
        # Features are correlated to create realistic patterns
        data = np.random.randn(self.num_samples, self.num_features)
        
        # Add correlations between features (e.g., age, blood pressure, etc.)
        for i in range(0, self.num_features - 1, 5):
            correlation = 0.3
            data[:, i+1] = data[:, i] * correlation + np.sqrt(1 - correlation**2) * np.random.randn(self.num_samples)
        
        # Generate labels (diagnosis classes) based on feature patterns
        # Higher values in certain features lead to specific diagnoses
        feature_weights = np.random.randn(self.num_features, self.num_classes)
        logits = data @ feature_weights
        labels = np.argmax(logits + np.random.randn(self.num_samples, self.num_classes) * 0.5, axis=1)
        
        # Normalize data
        data = self.scaler.fit_transform(data)
        
        return data.astype(np.float32), labels.astype(np.int64)
    
    def _preprocess_real_data(self, df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """Preprocess real medical data (diabetes, etc.)."""
        # Select numeric features
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        
        # For diabetes dataset, outcome is usually the last column
        if 'Outcome' in df.columns:
            labels = df['Outcome'].values
            data = df[numeric_cols.drop('Outcome')].fillna(0).values
        elif 'label' in df.columns:
            labels = self.label_encoder.fit_transform(df['label'].values)
            data = df[numeric_cols.drop('label')].fillna(0).values
        else:
            # Use last column as label if it looks like binary classification
            if len(numeric_cols) > 0:
                last_col = numeric_cols[-1]
                if df[last_col].nunique() <= 10:  # Likely a label column
                    labels = df[last_col].values
                    data = df[numeric_cols[:-1]].fillna(0).values
                else:
                    # Derive labels
                    labels = self._derive_labels(df)
                    data = df[numeric_cols].fillna(0).values
            else:
                labels = self._derive_labels(df)
                data = df.fillna(0).values
        
        # Normalize
        data = self.scaler.fit_transform(data)
        
        return data.astype(np.float32), labels.astype(np.int64)
    
    def _derive_labels(self, df: pd.DataFrame) -> np.ndarray:
        """Derive labels from medical data if not explicitly provided."""
        # Simple clustering-based labeling
        from sklearn.cluster import KMeans
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        data = df[numeric_cols].fillna(0).values[:self.num_samples]
        kmeans = KMeans(n_clusters=self.num_classes, random_state=42, n_init=10)
        labels = kmeans.fit_predict(data)
        return labels
    
    def preprocess(self, data: np.ndarray) -> np.ndarray:
        """Preprocess medical data."""
        if not hasattr(self.scaler, 'mean_'):
            data = self.scaler.fit_transform(data)
        else:
            data = self.scaler.transform(data)
        return data
    
    def split_for_federated(self, data: np.ndarray, labels: np.ndarray, 
                          num_clients: int, iid: bool = True) -> List[Dataset]:
        """Split medical data for federated learning."""
        if iid:
            client_data_list = self.iid_split(data, labels, num_clients)
        else:
            client_data_list = self.non_iid_split(data, labels, num_clients, alpha=0.5)
        
        datasets = []
        for client_data, client_labels in client_data_list:
            datasets.append(BaseDataset(
                torch.FloatTensor(client_data),
                torch.LongTensor(client_labels)
            ))
        
        return datasets

