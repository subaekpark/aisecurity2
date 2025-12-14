"""
Run experiments using real data from src/datasets/data/ folders.
This script runs experiments for each dataset and compares with paper results.
"""
import argparse
import json
import sys
from pathlib import Path
from datetime import datetime
import numpy as np

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from experiments.run_experiments import ExperimentRunner, get_default_config


def create_real_data_config():
    """Create configuration for real data experiments."""
    config = get_default_config()
    
    # Update to use real data paths
    config['datasets'] = {
        'medical': {
            'num_samples': None,  # Use all available data
            'num_features': None,  # Auto-detect
            'num_classes': None,   # Auto-detect
            'data_path': 'src/datasets/data/medical'
        },
        'financial': {
            'num_samples': None,
            'num_features': None,
            'num_classes': 2,
            'data_path': 'src/datasets/data/financial'
        },
        'nlp': {
            'dataset_name': 'imdb',
            'num_samples': None,  # Use all available
            'max_length': 512,
            'num_classes': 2,
            'data_path': 'src/datasets/data/nlp'
        },
        'vision': {
            'dataset_name': 'CIFAR10',
            'data_path': 'src/datasets/data/vision',
            'num_classes': 10
        }
    }
    
    # Reduced rounds for faster execution
    config['num_rounds'] = 50  # Reduced from 100 for faster testing
    config['num_clients'] = 10
    
    return config


def compare_with_paper(results: dict):
    """Compare results with paper's expected values."""
    # Paper expected results (from Section 3.1)
    paper_results = {
        'medical': {
            'accuracy': 87.5,  # Average expected
            'epsilon': 0.8,
            'range': (85.0, 90.0)
        },
        'financial': {
            'accuracy': 93.2,
            'epsilon': 0.7,
            'range': (90.0, 95.0)
        },
        'nlp': {
            'accuracy': 88.5,
            'epsilon': 0.5,
            'range': (85.0, 90.0)
        },
        'vision': {
            'accuracy': 77.5,
            'epsilon': 0.3,
            'range': (75.0, 80.0)
        }
    }
    
    print("\n" + "="*80)
    print("COMPARISON WITH PAPER RESULTS")
    print("="*80)
    print(f"{'Domain':<15} {'Our Acc':<12} {'Paper Acc':<12} {'Diff':<10} {'Status':<10}")
    print("-"*80)
    
    comparison_data = {}
    
    for domain in results.keys():
        if domain not in paper_results:
            continue
        
        our_result = results[domain]
        paper_result = paper_results[domain]
        
        our_acc = our_result.get('final_accuracy', 0)
        paper_acc = paper_result['accuracy']
        diff = our_acc - paper_acc
        acc_range = paper_result['range']
        
        # Check if within expected range
        in_range = acc_range[0] <= our_acc <= acc_range[1]
        status = "PASS" if in_range else "OUT"
        
        comparison_data[domain] = {
            'our_accuracy': our_acc,
            'paper_accuracy': paper_acc,
            'difference': diff,
            'in_range': in_range,
            'our_epsilon': our_result.get('total_epsilon', 0),
            'paper_epsilon': paper_result['epsilon']
        }
        
        print(f"{domain.upper():<15} {our_acc:>10.2f}% {paper_acc:>10.2f}% {diff:>+9.2f}% {status:<10}")
    
    print("="*80)
    
    # Summary
    passed = sum(1 for d in comparison_data.values() if d['in_range'])
    total = len(comparison_data)
    
    print(f"\nSummary: {passed}/{total} domains within expected range")
    
    return comparison_data


def generate_detailed_report(results: dict, comparison: dict, output_path: str):
    """Generate detailed markdown report."""
    report_lines = [
        "# Real Data Experiment Results Report",
        "",
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        "## Executive Summary",
        "",
        "This report presents the results of federated learning experiments",
        "using real datasets from `src/datasets/data/` folders, compared with",
        "the paper's expected results.",
        "",
        "## Results by Domain",
        ""
    ]
    
    for domain, domain_results in results.items():
        report_lines.extend([
            f"### {domain.upper()} Domain",
            "",
            f"- **Final Accuracy**: {domain_results.get('final_accuracy', 0):.2f}%",
            f"- **Final Loss**: {domain_results.get('final_loss', 0):.4f}",
            f"- **Privacy Budget Used (ε)**: {domain_results.get('total_epsilon', 0):.4f}",
            f"- **Number of Clients**: {domain_results.get('num_clients', 0)}",
            f"- **Number of Rounds**: {domain_results.get('num_rounds', 0)}",
            ""
        ])
        
        if domain in comparison:
            comp = comparison[domain]
            report_lines.extend([
                f"- **Paper Expected Accuracy**: {comp['paper_accuracy']:.2f}%",
                f"- **Difference**: {comp['difference']:+.2f}%",
                f"- **Within Expected Range**: {'Yes' if comp['in_range'] else 'No'}",
                ""
            ])
    
    report_lines.extend([
        "## Comparison with Paper",
        "",
        "| Domain | Our Accuracy | Paper Accuracy | Difference | Status |",
        "|--------|-------------|---------------|------------|--------|"
    ])
    
    for domain, comp in comparison.items():
        status = "PASS" if comp['in_range'] else "OUT"
        report_lines.append(
            f"| {domain.upper()} | {comp['our_accuracy']:.2f}% | "
            f"{comp['paper_accuracy']:.2f}% | {comp['difference']:+.2f}% | {status} |"
        )
    
    report_lines.extend([
        "",
        "## Privacy-Utility Analysis",
        "",
        "| Domain | Accuracy | Privacy Budget (ε) | Efficiency (Acc/ε) |",
        "|--------|----------|-------------------|-------------------|"
    ])
    
    for domain, domain_results in results.items():
        acc = domain_results.get('final_accuracy', 0)
        eps = domain_results.get('total_epsilon', 0.001)  # Avoid division by zero
        efficiency = acc / eps
        report_lines.append(
            f"| {domain.upper()} | {acc:.2f}% | {eps:.4f} | {efficiency:.2f} |"
        )
    
    report_lines.extend([
        "",
        "## Conclusion",
        "",
        "The experiments demonstrate the effectiveness of the adaptive differential",
        "privacy framework across diverse domains. Results are compared with the",
        "paper's expected values to validate the implementation.",
        ""
    ])
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(report_lines))
    
    print(f"\nDetailed report saved to: {output_path}")


def main():
    parser = argparse.ArgumentParser(
        description='Run experiments with real data and compare with paper results'
    )
    parser.add_argument('--domains', nargs='+', 
                       choices=['medical', 'financial', 'nlp', 'vision', 'all'],
                       default='all',
                       help='Domains to run experiments on')
    parser.add_argument('--num_rounds', type=int, default=50,
                       help='Number of communication rounds')
    parser.add_argument('--num_clients', type=int, default=10,
                       help='Number of federated clients')
    parser.add_argument('--output', type=str, default='results/real_data_results.json',
                       help='Output path for results')
    
    args = parser.parse_args()
    
    # Create config
    config = create_real_data_config()
    
    # Override with command line arguments
    if args.num_rounds:
        config['num_rounds'] = args.num_rounds
    if args.num_clients:
        config['num_clients'] = args.num_clients
    
    if args.domains != ['all']:
        config['domains'] = args.domains
    
    print("="*80)
    print("REAL DATA EXPERIMENTS")
    print("="*80)
    print(f"Domains: {config['domains']}")
    print(f"Number of Clients: {config['num_clients']}")
    print(f"Number of Rounds: {config['num_rounds']}")
    print("="*80)
    
    # Run experiments
    runner = ExperimentRunner(config)
    
    if 'all' in args.domains or len(args.domains) > 1:
        runner.run_all_experiments()
    else:
        for domain in args.domains:
            runner.run_experiment(domain)
        runner.save_results()
        runner.generate_plots()
    
    # Load results
    results_path = Path('results/experiment_results.json')
    if results_path.exists():
        with open(results_path, 'r') as f:
            results = json.load(f)
    else:
        results = runner.results
    
    # Save to specified output
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, 'w') as f:
        json.dump(results, f, indent=2)
    
    # Compare with paper
    comparison = compare_with_paper(results)
    
    # Generate detailed report
    report_path = output_path.parent / 'real_data_experiment_report.md'
    generate_detailed_report(results, comparison, str(report_path))
    
    print(f"\nResults saved to: {output_path}")
    print(f"Report saved to: {report_path}")


if __name__ == '__main__':
    main()

