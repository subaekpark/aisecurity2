"""
Main experiment runner for reproducing paper results.
"""
import argparse
import yaml
import torch
import torch.nn as nn
from torch.utils.data import DataLoader
import numpy as np
import json
import os
from pathlib import Path
from tqdm import tqdm
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.datasets import (
    MedicalDataLoader, FinancialDataLoader, NLPDataLoader, VisionDataLoader
)
from src.models import SimpleMLP, SimpleCNN, TextCNN, VisionModel
from src.federated_learning import FederatedServer, FederatedClient, ModelAggregator
from src.privacy import AdaptiveDifferentialPrivacy, ContextAwarePrivacyBudget
from src.utils import compute_metrics, plot_training_history, plot_privacy_tradeoff


class ExperimentRunner:
    """Main experiment runner."""
    
    def __init__(self, config: dict):
        """
        Initialize experiment runner.
        
        Args:
            config: Experiment configuration dictionary
        """
        self.config = config
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.results = {}
        
        # Set random seeds for reproducibility
        self._set_seeds(config.get('seed', 42))
    
    def _set_seeds(self, seed: int):
        """Set random seeds for reproducibility."""
        torch.manual_seed(seed)
        np.random.seed(seed)
        if torch.cuda.is_available():
            torch.cuda.manual_seed(seed)
            torch.cuda.manual_seed_all(seed)
    
    def load_dataset(self, domain: str):
        """Load dataset for a given domain."""
        dataset_config = self.config['datasets'][domain]
        
        if domain == 'medical':
            loader = MedicalDataLoader(
                num_samples=dataset_config.get('num_samples', 10000),
                num_features=dataset_config.get('num_features', 50),
                num_classes=dataset_config.get('num_classes', 5)
            )
            train_data, train_labels = loader.load_data()
            test_data, test_labels = train_data[:len(train_data)//10], train_labels[:len(train_labels)//10]
            train_data, train_labels = train_data[len(train_data)//10:], train_labels[len(train_labels)//10:]
            
            return loader, train_data, train_labels, test_data, test_labels
        
        elif domain == 'financial':
            loader = FinancialDataLoader(
                num_samples=dataset_config.get('num_samples', 284807),
                num_features=dataset_config.get('num_features', 28),
                num_classes=dataset_config.get('num_classes', 2)
            )
            train_data, train_labels = loader.load_data()
            test_data, test_labels = train_data[:len(train_data)//10], train_labels[:len(train_labels)//10]
            train_data, train_labels = train_data[len(train_data)//10:], train_labels[len(train_labels)//10:]
            
            return loader, train_data, train_labels, test_data, test_labels
        
        elif domain == 'nlp':
            loader = NLPDataLoader(
                dataset_name=dataset_config.get('dataset_name', 'imdb'),
                num_samples=dataset_config.get('num_samples', 50000),
                max_length=dataset_config.get('max_length', 512)
            )
            train_data, train_labels = loader.load_data()
            test_data, test_labels = train_data[:len(train_data)//10], train_labels[:len(train_labels)//10]
            train_data, train_labels = train_data[len(train_data)//10:], train_labels[len(train_labels)//10:]
            
            return loader, train_data, train_labels, test_data, test_labels
        
        elif domain == 'vision':
            loader = VisionDataLoader(
                dataset_name=dataset_config.get('dataset_name', 'CIFAR10'),
                data_path=dataset_config.get('data_path', './data')
            )
            train_dataset, test_dataset = loader.load_data()
            
            # Extract data and labels
            train_data = [train_dataset[i][0] for i in range(len(train_dataset))]
            train_labels = np.array([train_dataset[i][1] for i in range(len(train_dataset))])
            test_data = [test_dataset[i][0] for i in range(len(test_dataset))]
            test_labels = np.array([test_dataset[i][1] for i in range(len(test_dataset))])
            
            return loader, train_data, train_labels, test_data, test_labels
        
        else:
            raise ValueError(f"Unknown domain: {domain}")
    
    def create_model(self, domain: str, input_dim: int = None, num_classes: int = None):
        """Create model for a given domain."""
        model_config = self.config.get('model', {})
        
        if domain == 'medical' or domain == 'financial':
            if input_dim is None:
                input_dim = self.config['datasets'][domain].get('num_features', 50)
            if num_classes is None:
                num_classes = self.config['datasets'][domain].get('num_classes', 2)
            
            return SimpleMLP(
                input_dim=input_dim,
                num_classes=num_classes,
                hidden_dims=model_config.get('hidden_dims', [128, 64])
            )
        
        elif domain == 'nlp':
            if num_classes is None:
                num_classes = self.config['datasets'][domain].get('num_classes', 2)
            
            vocab_size = 30522  # BERT vocab size
            return TextCNN(
                vocab_size=vocab_size,
                embed_dim=model_config.get('embed_dim', 128),
                num_classes=num_classes,
                num_filters=model_config.get('num_filters', 100)
            )
        
        elif domain == 'vision':
            if num_classes is None:
                num_classes = self.config['datasets'][domain].get('num_classes', 10)
            
            return VisionModel(num_classes=num_classes)
        
        else:
            raise ValueError(f"Unknown domain: {domain}")
    
    def run_experiment(self, domain: str):
        """Run experiment for a given domain."""
        print(f"\n{'='*60}")
        print(f"Running experiment for {domain.upper()} domain")
        print(f"{'='*60}\n")
        
        # Load dataset
        loader, train_data, train_labels, test_data, test_labels = self.load_dataset(domain)
        
        # Create model
        if domain == 'vision':
            model = self.create_model(domain)
        elif domain == 'nlp':
            model = self.create_model(domain)
        else:
            input_dim = train_data.shape[1] if hasattr(train_data, 'shape') else len(train_data[0].flatten())
            num_classes = len(np.unique(train_labels))
            model = self.create_model(domain, input_dim=input_dim, num_classes=num_classes)
        
        # Setup federated learning
        num_clients = self.config.get('num_clients', 10)
        num_rounds = self.config.get('num_rounds', 100)
        iid = self.config.get('iid', True)
        
        # Split data for federated learning
        if domain == 'vision':
            train_dataset, test_dataset_full = loader.load_data()
            client_datasets = loader.split_for_federated(
                train_dataset, train_labels, num_clients, iid=iid
            )
            test_loader = loader.create_dataloader(test_dataset_full, batch_size=64, shuffle=False)
        else:
            client_datasets = loader.split_for_federated(
                train_data, train_labels, num_clients, iid=iid
            )
            
            # Create test loader
            if domain == 'nlp':
                from src.datasets.data_loader import BaseDataset
                test_dataset = BaseDataset(
                    torch.LongTensor(test_data[:, :loader.max_length]),
                    torch.LongTensor(test_labels)
                )
            else:
                from src.datasets.data_loader import BaseDataset
                test_dataset = BaseDataset(
                    torch.FloatTensor(test_data),
                    torch.LongTensor(test_labels)
                )
            test_loader = loader.create_dataloader(test_dataset, batch_size=64, shuffle=False)
        
        # Setup privacy
        privacy_config = self.config.get('privacy', {})
        privacy_budget = ContextAwarePrivacyBudget(
            base_epsilon=privacy_config.get('base_epsilon', 1.0),
            delta=privacy_config.get('delta', 1e-5)
        )
        adaptive_dp = AdaptiveDifferentialPrivacy(
            privacy_budget=privacy_budget,
            max_grad_norm=privacy_config.get('max_grad_norm', 1.0)
        )
        
        # Allocate privacy budget for each round (simulate usage)
        num_rounds = self.config.get('num_rounds', 100)
        for round_num in range(num_rounds):
            epsilon_allocated = adaptive_dp.allocate_round_budget(
                domain=domain,
                round_num=round_num,
                total_rounds=num_rounds
            )
        
        # Setup aggregator
        aggregator = ModelAggregator(
            aggregation_method=self.config.get('aggregation_method', 'fedavg'),
            byzantine_robust=self.config.get('byzantine_robust', True)
        )
        
        # Setup server
        server = FederatedServer(model, aggregator, device=self.device)
        
        # Create clients
        clients = []
        for i, client_dataset in enumerate(client_datasets):
            client_loader = loader.create_dataloader(
                client_dataset,
                batch_size=self.config.get('batch_size', 32),
                shuffle=True
            )
            
            # Create client model
            if domain == 'vision':
                client_model = self.create_model(domain)
            elif domain == 'nlp':
                client_model = self.create_model(domain)
            else:
                input_dim = train_data.shape[1] if hasattr(train_data, 'shape') else len(train_data[0].flatten())
                num_classes = len(np.unique(train_labels))
                client_model = self.create_model(domain, input_dim=input_dim, num_classes=num_classes)
            
            client = FederatedClient(
                client_id=i,
                model=client_model,
                train_loader=client_loader,
                device=self.device,
                learning_rate=self.config.get('learning_rate', 0.01),
                local_epochs=self.config.get('local_epochs', 5)
            )
            clients.append(client)
        
        # Run federated training
        training_history = server.train_federated(
            clients=clients,
            num_rounds=num_rounds,
            test_loader=test_loader,
            verbose=True
        )
        
        # Final evaluation
        final_eval = server.evaluate_global_model(test_loader)
        
        # Collect results
        domain_results = {
            'domain': domain,
            'final_accuracy': final_eval['accuracy'],
            'final_loss': final_eval['loss'],
            'training_history': training_history,
            'num_clients': num_clients,
            'num_rounds': num_rounds,
            'total_epsilon': privacy_budget.total_epsilon_used
        }
        
        self.results[domain] = domain_results
        
        print(f"\n{domain.upper()} Results:")
        print(f"  Final Accuracy: {final_eval['accuracy']:.2f}%")
        print(f"  Final Loss: {final_eval['loss']:.4f}")
        print(f"  Total Privacy Budget Used: {privacy_budget.total_epsilon_used:.4f}")
        
        return domain_results
    
    def run_all_experiments(self):
        """Run experiments for all domains."""
        domains = self.config.get('domains', ['medical', 'financial', 'nlp', 'vision'])
        
        for domain in domains:
            try:
                self.run_experiment(domain)
            except Exception as e:
                print(f"Error in {domain} experiment: {e}")
                import traceback
                traceback.print_exc()
        
        # Save results
        self.save_results()
        
        # Generate plots
        self.generate_plots()
    
    def save_results(self):
        """Save experiment results."""
        results_dir = Path('results')
        results_dir.mkdir(exist_ok=True)
        
        # Convert numpy types to native Python types for JSON
        def convert_to_serializable(obj):
            if isinstance(obj, np.integer):
                return int(obj)
            elif isinstance(obj, np.floating):
                return float(obj)
            elif isinstance(obj, np.ndarray):
                return obj.tolist()
            elif isinstance(obj, dict):
                return {k: convert_to_serializable(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [convert_to_serializable(item) for item in obj]
            return obj
        
        serializable_results = convert_to_serializable(self.results)
        
        results_file = results_dir / 'experiment_results.json'
        with open(results_file, 'w') as f:
            json.dump(serializable_results, f, indent=2)
        
        print(f"\nResults saved to {results_file}")
    
    def generate_plots(self):
        """Generate visualization plots."""
        results_dir = Path('results')
        results_dir.mkdir(exist_ok=True)
        
        for domain, domain_results in self.results.items():
            # Plot training history
            plot_training_history(
                domain_results['training_history'],
                save_path=results_dir / f'{domain}_training_history.png'
            )
        
        # Plot privacy-utility trade-off
        privacy_budgets = [r['total_epsilon'] for r in self.results.values()]
        accuracies = [r['final_accuracy'] for r in self.results.values()]
        
        if len(privacy_budgets) > 0:
            plot_privacy_tradeoff(
                privacy_budgets,
                accuracies,
                save_path=results_dir / 'privacy_utility_tradeoff.png'
            )


def load_config(config_path: str) -> dict:
    """Load configuration from YAML file."""
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    return config


def main():
    parser = argparse.ArgumentParser(description='Run federated learning experiments')
    parser.add_argument('--config', type=str, default='experiments/configs/default_config.yaml',
                       help='Path to configuration file')
    parser.add_argument('--dataset', type=str, choices=['medical', 'financial', 'nlp', 'vision', 'all'],
                       default='all', help='Dataset to run experiment on')
    parser.add_argument('--num_clients', type=int, default=None,
                       help='Number of federated clients')
    parser.add_argument('--num_rounds', type=int, default=None,
                       help='Number of communication rounds')
    
    args = parser.parse_args()
    
    # Load config
    if os.path.exists(args.config):
        config = load_config(args.config)
    else:
        # Use default config
        config = get_default_config()
    
    # Override config with command line arguments
    if args.num_clients:
        config['num_clients'] = args.num_clients
    if args.num_rounds:
        config['num_rounds'] = args.num_rounds
    if args.dataset != 'all':
        config['domains'] = [args.dataset]
    
    # Run experiments
    runner = ExperimentRunner(config)
    
    if args.dataset == 'all':
        runner.run_all_experiments()
    else:
        runner.run_experiment(args.dataset)
        runner.save_results()
        runner.generate_plots()


def get_default_config() -> dict:
    """Get default configuration matching paper settings."""
    return {
        'seed': 42,
        'num_clients': 10,
        'num_rounds': 100,
        'batch_size': 32,
        'learning_rate': 0.01,
        'local_epochs': 5,
        'iid': True,
        'aggregation_method': 'fedavg',
        'byzantine_robust': True,
        'domains': ['medical', 'financial', 'nlp', 'vision'],
        'datasets': {
            'medical': {
                'num_samples': 10000,
                'num_features': 50,
                'num_classes': 5
            },
            'financial': {
                'num_samples': 284807,
                'num_features': 28,
                'num_classes': 2
            },
            'nlp': {
                'dataset_name': 'imdb',
                'num_samples': 50000,
                'max_length': 512,
                'num_classes': 2
            },
            'vision': {
                'dataset_name': 'CIFAR10',
                'data_path': './data',
                'num_classes': 10
            }
        },
        'model': {
            'hidden_dims': [128, 64],
            'embed_dim': 128,
            'num_filters': 100
        },
        'privacy': {
            'base_epsilon': 1.0,
            'delta': 1e-5,
            'max_grad_norm': 1.0
        }
    }


if __name__ == '__main__':
    main()

