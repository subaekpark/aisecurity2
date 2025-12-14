"""
Check the status of running experiments.
"""
import json
import time
from pathlib import Path
from datetime import datetime


def check_results():
    """Check current experiment results."""
    results_path = Path('results/real_data_results.json')
    
    if not results_path.exists():
        print("실험 결과 파일이 아직 생성되지 않았습니다.")
        return None
    
    with open(results_path, 'r') as f:
        results = json.load(f)
    
    return results


def print_status(results):
    """Print experiment status."""
    expected_domains = ['medical', 'financial', 'nlp', 'vision']
    
    print("\n" + "="*80)
    print("실험 진행 상황")
    print("="*80)
    print(f"확인 시간: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    for domain in expected_domains:
        if domain in results:
            result = results[domain]
            acc = result.get('final_accuracy', 0)
            rounds = result.get('num_rounds', 0)
            clients = result.get('num_clients', 0)
            epsilon = result.get('total_epsilon', 0)
            
            print(f"[OK] {domain.upper():<12} 완료")
            print(f"  정확도: {acc:.2f}%")
            print(f"  라운드: {rounds}, 클라이언트: {clients}")
            print(f"  프라이버시 예산: {epsilon:.4f}")
            print()
        else:
            print(f"[...] {domain.upper():<12} 진행 중 또는 미시작")
            print()
    
    completed = len(results)
    total = len(expected_domains)
    print(f"완료: {completed}/{total} 도메인")
    print("="*80)


def main():
    """Main function."""
    results = check_results()
    
    if results:
        print_status(results)
        
        # Check if all domains are complete
        expected_domains = ['medical', 'financial', 'nlp', 'vision']
        if all(domain in results for domain in expected_domains):
            print("\n모든 실험이 완료되었습니다!")
            print("비교 리포트를 생성하려면:")
            print("  python experiments/compare_results.py")
    else:
        print("\n실험이 아직 진행 중이거나 시작되지 않았습니다.")
        print("잠시 후 다시 확인하세요.")


if __name__ == '__main__':
    main()

