"""
Monitor experiment progress in real-time.
"""
import json
import time
from pathlib import Path
from datetime import datetime


def monitor():
    """Monitor experiment progress."""
    results_path = Path('results/real_data_results.json')
    expected_domains = ['medical', 'financial', 'nlp', 'vision']
    
    print("\n" + "="*80)
    print("EXPERIMENT MONITOR")
    print("="*80)
    print("Monitoring experiment progress...")
    print("Press Ctrl+C to stop monitoring\n")
    
    last_completed = set()
    
    try:
        while True:
            if results_path.exists():
                with open(results_path, 'r', encoding='utf-8') as f:
                    results = json.load(f)
                
                completed = set(results.keys())
                new_completed = completed - last_completed
                
                if new_completed:
                    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] New completion detected!")
                    for domain in new_completed:
                        result = results[domain]
                        acc = result.get('final_accuracy', 0)
                        rounds = result.get('num_rounds', 0)
                        print(f"  - {domain.upper()}: {acc:.2f}% (Rounds: {rounds})")
                    last_completed = completed
                
                if len(completed) == len(expected_domains):
                    print("\n" + "="*80)
                    print("ALL EXPERIMENTS COMPLETED!")
                    print("="*80)
                    break
                
                status = f"Progress: {len(completed)}/{len(expected_domains)} domains"
                print(f"\r[{datetime.now().strftime('%H:%M:%S')}] {status}", end='', flush=True)
            else:
                print(f"\r[{datetime.now().strftime('%H:%M:%S')}] Waiting for results file...", end='', flush=True)
            
            time.sleep(5)  # Check every 5 seconds
            
    except KeyboardInterrupt:
        print("\n\nMonitoring stopped by user.")
    
    # Final status
    if results_path.exists():
        with open(results_path, 'r', encoding='utf-8') as f:
            results = json.load(f)
        
        print("\n" + "="*80)
        print("FINAL STATUS")
        print("="*80)
        for domain in expected_domains:
            if domain in results:
                result = results[domain]
                acc = result.get('final_accuracy', 0)
                print(f"{domain.upper()}: {acc:.2f}% - COMPLETED")
            else:
                print(f"{domain.upper()}: PENDING")
        print("="*80)


if __name__ == '__main__':
    monitor()



