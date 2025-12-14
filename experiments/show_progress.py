"""
Show experiment progress in a clear format.
"""
import json
from pathlib import Path
from datetime import datetime


def main():
    """Show experiment progress."""
    results_path = Path('results/real_data_results.json')
    
    print("\n" + "="*80)
    print("EXPERIMENT PROGRESS REPORT")
    print("="*80)
    print(f"Check time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    if not results_path.exists():
        print("No results file found. Experiments may not have started yet.")
        print("\nTo start experiments, run:")
        print("  python experiments/run_real_data_experiments.py --domains all --num_rounds 100 --num_clients 10")
        return
    
    with open(results_path, 'r', encoding='utf-8') as f:
        results = json.load(f)
    
    expected_domains = {
        'medical': {'name': 'Medical', 'expected_acc': 87.5, 'expected_eps': 0.8},
        'financial': {'name': 'Financial', 'expected_acc': 93.2, 'expected_eps': 0.7},
        'nlp': {'name': 'NLP', 'expected_acc': 88.5, 'expected_eps': 0.5},
        'vision': {'name': 'Vision', 'expected_acc': 77.5, 'expected_eps': 0.3}
    }
    
    print(f"{'Domain':<15} {'Status':<12} {'Accuracy':<15} {'Epsilon':<15} {'Rounds':<10} {'Clients':<10}")
    print("-"*80)
    
    completed = 0
    for domain, info in expected_domains.items():
        if domain in results:
            result = results[domain]
            acc = result.get('final_accuracy', 0)
            eps = result.get('total_epsilon', 0)
            rounds = result.get('num_rounds', 0)
            clients = result.get('num_clients', 0)
            
            # Compare with expected
            acc_diff = acc - info['expected_acc']
            eps_diff = eps - info['expected_eps']
            
            status = "COMPLETED"
            acc_str = f"{acc:.2f}% ({acc_diff:+.1f}%)"
            eps_str = f"{eps:.4f} ({eps_diff:+.4f})"
            
            print(f"{info['name']:<15} {status:<12} {acc_str:<15} {eps_str:<15} {rounds:<10} {clients:<10}")
            completed += 1
        else:
            print(f"{info['name']:<15} {'PENDING':<12} {'-':<15} {'-':<15} {'-':<10} {'-':<10}")
    
    print("-"*80)
    print(f"\nProgress: {completed}/{len(expected_domains)} domains completed ({completed/len(expected_domains)*100:.0f}%)")
    
    if completed < len(expected_domains):
        print(f"\nRemaining: {len(expected_domains) - completed} domains")
        print("\nTo continue experiments, you can:")
        print("  1. Wait for background process to complete")
        print("  2. Run sequentially: python experiments/run_domain_sequentially.py")
        print("  3. Run individual domains:")
        for domain, info in expected_domains.items():
            if domain not in results:
                print(f"     python experiments/run_real_data_experiments.py --domains {domain} --num_rounds 100 --num_clients 10")
    
    if completed > 0:
        print("\n" + "="*80)
        print("COMPLETED EXPERIMENTS SUMMARY")
        print("="*80)
        
        for domain, info in expected_domains.items():
            if domain in results:
                result = results[domain]
                acc = result.get('final_accuracy', 0)
                eps = result.get('total_epsilon', 0)
                expected_acc = info['expected_acc']
                expected_eps = info['expected_eps']
                
                print(f"\n{info['name']} Domain:")
                print(f"  Accuracy: {acc:.2f}% (Expected: {expected_acc:.2f}%, Diff: {acc-expected_acc:+.2f}%)")
                print(f"  Privacy Budget: {eps:.4f} (Expected: {expected_eps:.1f}, Diff: {eps-expected_eps:+.4f})")
                print(f"  Rounds: {result.get('num_rounds', 0)}, Clients: {result.get('num_clients', 0)}")
        
        print("\n" + "="*80)
        print("To generate comparison report:")
        print("  python experiments/compare_results.py")
    
    print("="*80)


if __name__ == '__main__':
    main()



