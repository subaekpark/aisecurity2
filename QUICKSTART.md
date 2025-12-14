# Quick Start Guide

This guide will help you quickly set up and run the experiments to reproduce the paper results.

## Installation

1. **Clone or navigate to the project directory:**
```bash
cd ai_security2
```

2. **Create a virtual environment (recommended):**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

## Running Experiments

### Option 1: Run All Experiments (Recommended)

Run all experiments matching the paper configuration:

```bash
python experiments/run_experiments.py --config experiments/configs/paper_config.yaml
```

This will run experiments on all 4 domains (medical, financial, NLP, vision) and generate results.

### Option 2: Run Individual Domain Experiments

Run experiments for a specific domain:

```bash
# Medical domain
python experiments/run_experiments.py --dataset medical --num_clients 10 --num_rounds 100

# Financial domain
python experiments/run_experiments.py --dataset financial --num_clients 10 --num_rounds 100

# NLP domain
python experiments/run_experiments.py --dataset nlp --num_clients 10 --num_rounds 100

# Vision domain
python experiments/run_experiments.py --dataset vision --num_clients 10 --num_rounds 100
```

### Option 3: Custom Configuration

Create your own configuration file and run:

```bash
python experiments/run_experiments.py --config your_config.yaml
```

## Viewing Results

After running experiments, results will be saved in the `results/` directory:

1. **JSON Results:**
   - `results/experiment_results.json` - Detailed results in JSON format

2. **Visualizations:**
   - `results/{domain}_training_history.png` - Training curves for each domain
   - `results/privacy_utility_tradeoff.png` - Privacy-utility trade-off analysis

3. **Generate Report:**
```bash
python experiments/analyze_results.py --results results/experiment_results.json --output results/experiment_report.md
```

## Expected Results

Based on the paper's experimental setup (Section 3.1), you should expect results similar to:

| Domain | Accuracy (%) | Privacy Budget (ε) |
|--------|-------------|-------------------|
| Medical | ~85-90% | ~0.8 |
| Financial | ~90-95% | ~0.7 |
| NLP | ~85-90% | ~0.5 |
| Vision | ~75-80% | ~0.3 |

*Note: Actual results may vary slightly due to randomness, but should be within similar ranges.*

## Troubleshooting

### CUDA Out of Memory
If you encounter CUDA out of memory errors:
- Reduce batch size in config: `batch_size: 16`
- Reduce number of clients: `num_clients: 5`
- Use CPU: The code will automatically fall back to CPU if CUDA is not available

### Dataset Download Issues
- Vision datasets (CIFAR-10) will be automatically downloaded
- NLP datasets require internet connection for HuggingFace datasets
- Medical and Financial datasets use synthetic data if real data is not available

### Long Training Time
- Reduce `num_rounds` for faster testing: `num_rounds: 20`
- Reduce `local_epochs`: `local_epochs: 2`
- Use smaller datasets for quick tests

## Next Steps

1. Review the generated results and plots
2. Compare with paper results using: `python experiments/analyze_results.py --compare`
3. Modify configurations to explore different settings
4. Check `README.md` for detailed documentation

## Support

For issues or questions, please refer to the main README.md file.

