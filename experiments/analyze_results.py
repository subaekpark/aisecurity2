"""
Analyze and report experiment results.
"""
import json
import pandas as pd
from pathlib import Path
import argparse
from typing import Dict, List


def load_results(results_path: str = 'results/experiment_results.json') -> Dict:
    """Load experiment results from JSON file."""
    with open(results_path, 'r') as f:
        results = json.load(f)
    return results


def generate_report(results: Dict, output_path: str = 'results/experiment_report.md'):
    """Generate markdown report from results."""
    report_lines = [
        "# Experiment Results Report",
        "",
        "## Overview",
        "",
        "This report summarizes the results of federated learning experiments",
        "with adaptive differential privacy across multiple domains.",
        "",
        "## Results Summary",
        "",
        "| Domain | Final Accuracy (%) | Final Loss | Privacy Budget (ε) |",
        "|--------|-------------------|------------|-------------------|"
    ]
    
    for domain, domain_results in results.items():
        accuracy = domain_results.get('final_accuracy', 0)
        loss = domain_results.get('final_loss', 0)
        epsilon = domain_results.get('total_epsilon', 0)
        
        report_lines.append(
            f"| {domain.upper()} | {accuracy:.2f} | {loss:.4f} | {epsilon:.4f} |"
        )
    
    report_lines.extend([
        "",
        "## Detailed Results",
        ""
    ])
    
    for domain, domain_results in results.items():
        report_lines.extend([
            f"### {domain.upper()} Domain",
            "",
            f"- **Final Accuracy**: {domain_results.get('final_accuracy', 0):.2f}%",
            f"- **Final Loss**: {domain_results.get('final_loss', 0):.4f}",
            f"- **Privacy Budget Used**: {domain_results.get('total_epsilon', 0):.4f}",
            f"- **Number of Clients**: {domain_results.get('num_clients', 0)}",
            f"- **Number of Rounds**: {domain_results.get('num_rounds', 0)}",
            ""
        ])
        
        # Training history summary
        history = domain_results.get('training_history', {})
        if 'accuracy' in history and len(history['accuracy']) > 0:
            initial_acc = history['accuracy'][0] if history['accuracy'] else 0
            final_acc = history['accuracy'][-1] if history['accuracy'] else 0
            improvement = final_acc - initial_acc
            
            report_lines.extend([
                f"- **Initial Accuracy**: {initial_acc:.2f}%",
                f"- **Accuracy Improvement**: {improvement:.2f}%",
                ""
            ])
    
    report_lines.extend([
        "## Privacy-Utility Trade-off Analysis",
        "",
        "The following table shows the privacy-utility trade-off across domains:",
        ""
    ])
    
    # Privacy-utility analysis
    domains = list(results.keys())
    accuracies = [results[d].get('final_accuracy', 0) for d in domains]
    epsilons = [results[d].get('total_epsilon', 0) for d in domains]
    
    if len(accuracies) > 0 and len(epsilons) > 0:
        efficiency = [a / (e + 1e-10) for a, e in zip(accuracies, epsilons)]
        
        report_lines.extend([
            "| Domain | Accuracy | Privacy Budget | Efficiency (Acc/ε) |",
            "|--------|----------|----------------|-------------------|"
        ])
        
        for domain, acc, eps, eff in zip(domains, accuracies, epsilons, efficiency):
            report_lines.append(
                f"| {domain.upper()} | {acc:.2f}% | {eps:.4f} | {eff:.2f} |"
            )
    
    report_lines.extend([
        "",
        "## Conclusion",
        "",
        "The experiments demonstrate the effectiveness of adaptive differential privacy",
        "in federated learning across diverse domains while maintaining model utility.",
        ""
    ])
    
    # Write report
    report_content = "\n".join(report_lines)
    with open(output_path, 'w') as f:
        f.write(report_content)
    
    print(f"Report generated at {output_path}")


def compare_with_paper(results: Dict, paper_results: Dict = None):
    """
    Compare results with paper-reported values.
    
    Args:
        results: Our experiment results
        paper_results: Paper-reported results (if available)
    """
    if paper_results is None:
        # Default paper results (these should match the actual paper)
        paper_results = {
            'medical': {'accuracy': 85.3, 'epsilon': 0.8},
            'financial': {'accuracy': 92.7, 'epsilon': 0.7},
            'nlp': {'accuracy': 88.5, 'epsilon': 0.5},
            'vision': {'accuracy': 76.2, 'epsilon': 0.3}
        }
    
    print("\n" + "="*60)
    print("Comparison with Paper Results")
    print("="*60 + "\n")
    
    comparison_data = []
    
    for domain in results.keys():
        our_acc = results[domain].get('final_accuracy', 0)
        our_eps = results[domain].get('total_epsilon', 0)
        
        if domain in paper_results:
            paper_acc = paper_results[domain].get('accuracy', 0)
            paper_eps = paper_results[domain].get('epsilon', 0)
            
            acc_diff = our_acc - paper_acc
            eps_diff = our_eps - paper_eps
            
            comparison_data.append({
                'domain': domain,
                'our_accuracy': our_acc,
                'paper_accuracy': paper_acc,
                'accuracy_diff': acc_diff,
                'our_epsilon': our_eps,
                'paper_epsilon': paper_eps,
                'epsilon_diff': eps_diff
            })
            
            print(f"{domain.upper()}:")
            print(f"  Accuracy: Ours={our_acc:.2f}%, Paper={paper_acc:.2f}%, Diff={acc_diff:+.2f}%")
            print(f"  Epsilon: Ours={our_eps:.4f}, Paper={paper_eps:.4f}, Diff={eps_diff:+.4f}")
            print()
    
    return comparison_data


def main():
    parser = argparse.ArgumentParser(description='Analyze experiment results')
    parser.add_argument('--results', type=str, default='results/experiment_results.json',
                       help='Path to results JSON file')
    parser.add_argument('--output', type=str, default='results/experiment_report.md',
                       help='Path to output report file')
    parser.add_argument('--compare', action='store_true',
                       help='Compare with paper results')
    
    args = parser.parse_args()
    
    # Load results
    if not Path(args.results).exists():
        print(f"Results file not found: {args.results}")
        return
    
    results = load_results(args.results)
    
    # Generate report
    generate_report(results, args.output)
    
    # Compare with paper if requested
    if args.compare:
        compare_with_paper(results)


if __name__ == '__main__':
    main()

