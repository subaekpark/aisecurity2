"""
NLP domain data loader for federated learning.
Uses IMDB reviews or other text classification datasets.
"""
import numpy as np
import pandas as pd
from typing import Tuple, List
import torch
from torch.utils.data import Dataset
from transformers import AutoTokenizer
from datasets import load_dataset

from .data_loader import BaseDataset, DataLoader


class NLPDataLoader(DataLoader):
    """Loader for NLP domain datasets."""
    
    def __init__(self, dataset_name: str = "imdb", num_samples: int = 50000,
                 max_length: int = 512, model_name: str = "bert-base-uncased"):
        """
        Initialize NLP data loader.
        
        Args:
            dataset_name: Name of the dataset ('imdb', 'ag_news', etc.)
            num_samples: Number of samples to use
            max_length: Maximum sequence length
            model_name: Pre-trained model name for tokenization
        """
        self.dataset_name = dataset_name
        self.num_samples = num_samples
        self.max_length = max_length
        self.model_name = model_name
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
    
    def load_data(self) -> Tuple[np.ndarray, np.ndarray]:
        """Load NLP dataset."""
        import os
        from pathlib import Path
        
        # Try to load from local IMDB data
        local_paths = [
            "src/datasets/data/nlp/train",
            "src/datasets/NLP_Large_Movie_dataset_aclImdb_v1/aclImdb/train",
        ]
        
        for local_path in local_paths:
            if os.path.exists(local_path):
                try:
                    return self._load_local_imdb(local_path)
                except Exception as e:
                    print(f"Error loading from {local_path}: {e}")
                    continue
        
        # Try HuggingFace datasets
        try:
            dataset = load_dataset(self.dataset_name)
            return self._preprocess_hf_dataset(dataset)
        except:
            print(f"Could not load {self.dataset_name}, generating synthetic data...")
            return self._generate_synthetic_data()
    
    def _load_local_imdb(self, train_path: str) -> Tuple[np.ndarray, np.ndarray]:
        """Load IMDB data from local directory."""
        import os
        
        texts = []
        labels = []
        
        # Load positive reviews
        pos_path = os.path.join(train_path, 'pos')
        if os.path.exists(pos_path):
            for filename in os.listdir(pos_path)[:self.num_samples//2]:
                if filename.endswith('.txt'):
                    filepath = os.path.join(pos_path, filename)
                    with open(filepath, 'r', encoding='utf-8') as f:
                        texts.append(f.read())
                        labels.append(1)
        
        # Load negative reviews
        neg_path = os.path.join(train_path, 'neg')
        if os.path.exists(neg_path):
            for filename in os.listdir(neg_path)[:self.num_samples//2]:
                if filename.endswith('.txt'):
                    filepath = os.path.join(neg_path, filename)
                    with open(filepath, 'r', encoding='utf-8') as f:
                        texts.append(f.read())
                        labels.append(0)
        
        if len(texts) == 0:
            raise ValueError("No text files found in IMDB directory")
        
        # Tokenize
        encoded = self.tokenizer(
            texts,
            padding='max_length',
            truncation=True,
            max_length=self.max_length,
            return_tensors='np'
        )
        
        input_ids = encoded['input_ids']
        data = input_ids.astype(np.int64)
        labels = np.array(labels).astype(np.int64)
        
        return data, labels
    
    def _preprocess_hf_dataset(self, dataset) -> Tuple[np.ndarray, np.ndarray]:
        """Preprocess HuggingFace dataset."""
        train_data = dataset['train']
        
        # Limit samples
        train_texts = train_data['text'][:self.num_samples]
        train_labels = train_data['label'][:self.num_samples]
        
        # Tokenize
        encoded = self.tokenizer(
            train_texts,
            padding='max_length',
            truncation=True,
            max_length=self.max_length,
            return_tensors='np'
        )
        
        # Get input_ids and attention_mask
        input_ids = encoded['input_ids']
        attention_mask = encoded['attention_mask']
        
        # Return input_ids as main data (attention_mask can be reconstructed)
        data = input_ids.astype(np.int64)  # Keep as int64 for token IDs
        labels = np.array(train_labels).astype(np.int64)
        
        return data, labels
    
    def _generate_synthetic_data(self) -> Tuple[np.ndarray, np.ndarray]:
        """Generate synthetic text-like data for NLP tasks."""
        np.random.seed(42)
        
        # Generate token-like sequences (simulating BERT tokenization)
        # Each sample is a sequence of token IDs
        vocab_size = self.tokenizer.vocab_size if hasattr(self.tokenizer, 'vocab_size') else 30522
        
        # Generate sequences
        data = np.random.randint(0, vocab_size, size=(self.num_samples, self.max_length))
        
        # Generate labels (binary classification for sentiment)
        labels = np.random.randint(0, 2, size=self.num_samples)
        
        # Add attention mask (all ones for synthetic data)
        attention_mask = np.ones((self.num_samples, self.max_length))
        data = np.concatenate([data, attention_mask], axis=1)
        
        return data.astype(np.float32), labels.astype(np.int64)
    
    def preprocess(self, data: np.ndarray) -> np.ndarray:
        """Preprocess NLP data (already tokenized)."""
        return data
    
    def split_for_federated(self, data: np.ndarray, labels: np.ndarray,
                          num_clients: int, iid: bool = True) -> List[Dataset]:
        """Split NLP data for federated learning."""
        if iid:
            client_data_list = self.iid_split(data, labels, num_clients)
        else:
            # Non-IID: each client gets mostly one class
            client_data_list = self.non_iid_split(data, labels, num_clients, alpha=0.1)
        
        datasets = []
        for client_data, client_labels in client_data_list:
            # client_data is already input_ids (int64)
            datasets.append(BaseDataset(
                torch.LongTensor(client_data),  # input_ids
                torch.LongTensor(client_labels)
            ))
        
        return datasets

