"""
Run experiments for each domain sequentially with progress tracking.
"""
import sys
import time
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent))

from experiments.run_real_data_experiments import ExperimentRunner, create_real_data_config


def run_domain_experiment(domain: str, config: dict):
    """Run experiment for a single domain."""
    print("\n" + "="*80)
    print(f"Starting {domain.upper()} domain experiment")
    print("="*80)
    print(f"Start time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Create runner
    runner = ExperimentRunner(config)
    
    # Run experiment
    start_time = time.time()
    try:
        result = runner.run_experiment(domain)
        elapsed_time = time.time() - start_time
        
        print(f"\n{domain.upper()} experiment completed in {elapsed_time/60:.1f} minutes")
        return result
    except Exception as e:
        print(f"\nError in {domain} experiment: {e}")
        import traceback
        traceback.print_exc()
        return None


def main():
    """Main function to run all domains sequentially."""
    domains = ['medical', 'financial', 'nlp', 'vision']
    
    # Create config
    config = create_real_data_config()
    config['num_rounds'] = 100
    config['num_clients'] = 10
    
    print("="*80)
    print("SEQUENTIAL DOMAIN EXPERIMENTS")
    print("="*80)
    print(f"Domains: {', '.join(domains)}")
    print(f"Rounds per domain: {config['num_rounds']}")
    print(f"Clients: {config['num_clients']}")
    print(f"Start time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*80)
    
    results = {}
    total_start_time = time.time()
    
    for i, domain in enumerate(domains, 1):
        print(f"\n[{i}/{len(domains)}] Processing {domain.upper()} domain...")
        
        result = run_domain_experiment(domain, config)
        
        if result:
            results[domain] = result
            
            # Save intermediate results
            import json
            results_path = Path('results/real_data_results.json')
            with open(results_path, 'w') as f:
                json.dump(results, f, indent=2, default=str)
            
            print(f"\nProgress: {i}/{len(domains)} domains completed")
        else:
            print(f"\nWarning: {domain} experiment failed, continuing...")
    
    total_elapsed = time.time() - total_start_time
    
    print("\n" + "="*80)
    print("ALL EXPERIMENTS COMPLETED")
    print("="*80)
    print(f"Total time: {total_elapsed/60:.1f} minutes ({total_elapsed/3600:.2f} hours)")
    print(f"Completed domains: {len(results)}/{len(domains)}")
    print("="*80)
    
    # Generate comparison report
    if results:
        print("\nGenerating comparison report...")
        from experiments.compare_results import generate_comparison_summary
        generate_comparison_summary(results)
        print("Report generated: results/comparison_summary.md")


if __name__ == '__main__':
    main()



