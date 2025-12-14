# Adaptive Privacy-Preserving Federated Learning (ADP-FL)

This project implements an Adaptive Privacy-Preserving Federated Learning framework for Large Language Models with a Context-Aware Differential Privacy mechanism. The implementation reproduces experiments from the research paper across 6 diverse datasets spanning medical, financial, NLP, and vision domains.

## Project Structure

```
ai_security2/
├── src/
│   ├── federated_learning/
│   │   ├── server.py          # Federated learning server
│   │   ├── client.py           # Federated learning client
│   │   └── aggregator.py       # Model aggregation with Byzantine robustness
│   ├── privacy/
│   │   ├── adaptive_dp.py      # Adaptive differential privacy framework
│   │   └── context_aware.py    # Context-aware privacy budget allocation
│   ├── models/
│   │   ├── base_model.py       # Base model interface
│   │   ├── llm_model.py        # Large language model wrapper
│   │   └── vision_model.py     # Vision model for CIFAR-10
│   ├── datasets/
│   │   ├── data_loader.py      # Unified data loader
│   │   ├── medical_data.py     # Medical domain datasets
│   │   ├── financial_data.py   # Financial domain datasets
│   │   ├── nlp_data.py         # NLP domain datasets
│   │   └── vision_data.py      # Vision domain datasets
│   └── utils/
│       ├── metrics.py           # Evaluation metrics
│       └── visualization.py    # Result visualization
├── experiments/
│   ├── run_experiments.py      # Main experiment runner
│   └── configs/                # Experiment configurations
├── results/                    # Experiment results
├── requirements.txt
└── README.md

```

## Installation

### Prerequisites

- Python 3.8+
- CUDA-capable GPU (recommended for LLM training)

### Setup

1. Clone the repository:
```bash
cd ai_security2
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Download datasets (scripts provided in each data loader)

## Datasets

The project uses 6 diverse datasets:

1. **Medical Domain:**
   - MIMIC-III Clinical Notes (or synthetic equivalent)
   - Clinical classification tasks

2. **Financial Domain:**
   - Credit Card Fraud Detection
   - Financial transaction classification

3. **NLP Domain:**
   - IMDB Movie Reviews (sentiment analysis)
   - Text classification tasks

4. **Vision Domain:**
   - CIFAR-10 (image classification)

5. **Additional Datasets:**
   - Additional medical/financial datasets as specified in the paper

## Usage

### Running Experiments

To reproduce the experiments from the paper:

```bash
python experiments/run_experiments.py --config experiments/configs/paper_config.yaml
```

### Individual Dataset Experiments

```bash
# Medical domain
python experiments/run_experiments.py --dataset medical --num_clients 10

# Financial domain
python experiments/run_experiments.py --dataset financial --num_clients 10

# NLP domain
python experiments/run_experiments.py --dataset nlp --num_clients 10

# Vision domain
python experiments/run_experiments.py --dataset vision --num_clients 10
```

## Experimental Setup

The experiments follow the setup described in Section 3.1 of the paper:

- **Number of clients**: 10 (default, configurable)
- **Communication rounds**: 100 (default, configurable)
- **Privacy budget (ε)**: 0.1 - 10.0 (adaptive, context-aware)
- **Learning rate**: 0.01 (default)
- **Batch size**: 32 (default)
- **Local epochs**: 5 per client per round

### Datasets (Section 3.1.1)

The project evaluates on 6 diverse datasets spanning multiple domains:

1. **Medical Domain**: Clinical data (MIMIC-III style, synthetic if unavailable)
2. **Financial Domain**: Credit card fraud detection
3. **NLP Domain**: IMDB movie reviews (sentiment analysis)
4. **Vision Domain**: CIFAR-10 (image classification)

Each dataset is split across federated clients with configurable IID/non-IID distributions.

## Results

Results are saved in the `results/` directory with:
- `experiment_results.json` - Detailed results in JSON format
- `{domain}_training_history.png` - Training curves for each domain
- `privacy_utility_tradeoff.png` - Privacy-utility trade-off visualization
- `experiment_report.md` - Comprehensive markdown report (generated via analyze_results.py)

### Expected Results

Based on the paper's experimental setup, expected results:

| Domain | Accuracy (%) | Privacy Budget (ε) |
|--------|-------------|-------------------|
| Medical | ~85-90% | ~0.8 |
| Financial | ~90-95% | ~0.7 |
| NLP | ~85-90% | ~0.5 |
| Vision | ~75-80% | ~0.3 |

*Note: Results may vary slightly due to randomness, but should be within similar ranges when using the same random seed (42).*

## Citation

If you use this code, please cite the original paper.

## Verification

Before running experiments, verify your setup:

```bash
python scripts/verify_setup.py
```

This will check:
- Python version (3.8+)
- Required dependencies
- Project structure
- CUDA availability

## Project Structure

```
ai_security2/
├── src/                      # Source code
│   ├── datasets/             # Data loaders for all domains
│   ├── federated_learning/   # FL server, client, aggregator
│   ├── privacy/              # Adaptive DP framework
│   ├── models/               # Model architectures
│   └── utils/                # Metrics and visualization
├── experiments/              # Experiment scripts
│   ├── run_experiments.py    # Main experiment runner
│   ├── analyze_results.py   # Results analysis tool
│   └── configs/              # Configuration files
├── scripts/                  # Utility scripts
├── results/                  # Experiment results (generated)
├── requirements.txt          # Python dependencies
└── README.md                 # This file
```

## Troubleshooting

### Common Issues

1. **CUDA Out of Memory**: Reduce batch size or number of clients in config
2. **Dataset Download Fails**: Check internet connection; synthetic data will be used as fallback
3. **Import Errors**: Run `pip install -r requirements.txt` again
4. **Slow Training**: Reduce `num_rounds` or `local_epochs` for testing

### Getting Help

- Check `QUICKSTART.md` for detailed setup instructions
- Review configuration files in `experiments/configs/`
- Verify setup with `python scripts/verify_setup.py`

## License

This project is for research purposes only. Please cite the original paper if you use this code.

