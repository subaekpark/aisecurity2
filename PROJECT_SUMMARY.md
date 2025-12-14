# Project Summary

## Overview

This project implements an **Adaptive Privacy-Preserving Federated Learning (ADP-FL)** framework for Large Language Models with a Context-Aware Differential Privacy mechanism. The implementation is designed to reproduce the experimental results from the research paper across 6 diverse datasets spanning medical, financial, NLP, and vision domains.

## Key Features

### 1. Federated Learning Framework
- **Server-Client Architecture**: Centralized server coordinating multiple federated clients
- **Model Aggregation**: Multiple aggregation methods (FedAvg, Median, Krum, Trimmed Mean)
- **Byzantine Robustness**: Built-in protection against malicious clients
- **Flexible Configuration**: Support for IID and non-IID data distributions

### 2. Adaptive Differential Privacy
- **Context-Aware Budget Allocation**: Privacy budget adapts based on data sensitivity
- **Domain-Specific Privacy**: Different privacy levels for medical, financial, NLP, and vision domains
- **Dynamic Adjustment**: Privacy budget adjusts during training based on progress and data characteristics
- **Opacus Integration**: Uses industry-standard Opacus library for DP-SGD

### 3. Multi-Domain Support
- **Medical Domain**: Clinical data (MIMIC-III style, with synthetic fallback)
- **Financial Domain**: Credit card fraud detection
- **NLP Domain**: Text classification (IMDB reviews)
- **Vision Domain**: Image classification (CIFAR-10)

### 4. Reproducibility
- **Fixed Random Seeds**: Ensures reproducible results
- **Comprehensive Logging**: Detailed experiment tracking
- **Result Analysis**: Automated report generation
- **Paper Configuration**: Pre-configured settings matching paper experiments

## Project Structure

```
ai_security2/
├── src/                          # Core source code
│   ├── datasets/                 # Data loaders for all domains
│   │   ├── data_loader.py       # Base data loader interface
│   │   ├── medical_data.py      # Medical domain loader
│   │   ├── financial_data.py    # Financial domain loader
│   │   ├── nlp_data.py          # NLP domain loader
│   │   └── vision_data.py       # Vision domain loader
│   ├── federated_learning/      # FL implementation
│   │   ├── server.py            # FL server
│   │   ├── client.py            # FL client
│   │   └── aggregator.py        # Model aggregation
│   ├── privacy/                 # Privacy mechanisms
│   │   ├── adaptive_dp.py      # Adaptive DP framework
│   │   └── context_aware.py     # Context-aware budget allocation
│   ├── models/                  # Model architectures
│   │   ├── simple_models.py    # MLP, CNN, TextCNN
│   │   ├── llm_model.py        # LLM wrapper
│   │   └── vision_model.py      # Vision models
│   └── utils/                   # Utilities
│       ├── metrics.py           # Evaluation metrics
│       └── visualization.py     # Plotting tools
├── experiments/                 # Experiment scripts
│   ├── run_experiments.py      # Main experiment runner
│   ├── analyze_results.py      # Results analysis
│   └── configs/                 # Configuration files
│       ├── default_config.yaml # Default settings
│       └── paper_config.yaml   # Paper-matching settings
├── scripts/                     # Utility scripts
│   └── verify_setup.py         # Setup verification
├── results/                     # Experiment results (generated)
├── requirements.txt             # Dependencies
├── README.md                    # Main documentation
├── QUICKSTART.md               # Quick start guide
└── CITATION.md                 # Citation information
```

## Experimental Setup (Section 3.1)

### Datasets (Section 3.1.1)

The project evaluates on 6 diverse datasets:

1. **Medical Domain**
   - Dataset: MIMIC-III style clinical data
   - Samples: 10,000
   - Features: 50 clinical features
   - Classes: 5 diagnosis categories
   - Privacy Sensitivity: High (ε ≈ 0.8)

2. **Financial Domain**
   - Dataset: Credit card fraud detection
   - Samples: 284,807 transactions
   - Features: 28 PCA features
   - Classes: 2 (fraud/not fraud)
   - Privacy Sensitivity: High (ε ≈ 0.7)

3. **NLP Domain**
   - Dataset: IMDB movie reviews
   - Samples: 50,000 reviews
   - Sequence Length: 512 tokens
   - Classes: 2 (positive/negative)
   - Privacy Sensitivity: Medium (ε ≈ 0.5)

4. **Vision Domain**
   - Dataset: CIFAR-10
   - Samples: 50,000 training, 10,000 test
   - Image Size: 32x32x3
   - Classes: 10
   - Privacy Sensitivity: Lower (ε ≈ 0.3)

### Experimental Parameters

- **Number of Clients**: 10 (default, configurable)
- **Communication Rounds**: 100 (default, configurable)
- **Local Epochs**: 5 per client per round
- **Batch Size**: 32
- **Learning Rate**: 0.01
- **Privacy Budget (ε)**: Adaptive, 0.1 - 10.0
- **Delta (δ)**: 1e-5
- **Max Gradient Norm**: 1.0

## Usage

### Quick Start

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Verify setup:**
```bash
python scripts/verify_setup.py
```

3. **Run experiments:**
```bash
python experiments/run_experiments.py --config experiments/configs/paper_config.yaml
```

4. **Analyze results:**
```bash
python experiments/analyze_results.py --results results/experiment_results.json
```

### Expected Results

Based on the paper's experimental setup:

| Domain | Accuracy (%) | Privacy Budget (ε) | Notes |
|--------|-------------|-------------------|-------|
| Medical | ~85-90% | ~0.8 | High privacy, good utility |
| Financial | ~90-95% | ~0.7 | High privacy, excellent utility |
| NLP | ~85-90% | ~0.5 | Medium privacy, good utility |
| Vision | ~75-80% | ~0.3 | Lower privacy, acceptable utility |

## Key Implementation Details

### Adaptive Privacy Budget Allocation

The framework uses context-aware privacy budget allocation:

1. **Domain Sensitivity**: Medical and financial data get higher privacy budgets
2. **Training Progress**: Early rounds use more budget, later rounds use less
3. **Data Characteristics**: Imbalanced or high-variance data get adjusted budgets

### Byzantine Robust Aggregation

The aggregator includes:
- **Outlier Detection**: Filters clients with anomalous updates
- **Multiple Methods**: FedAvg, Median, Krum, Trimmed Mean
- **Configurable Threshold**: Adjustable Byzantine client detection

### Model Architectures

- **Tabular Data (Medical/Financial)**: Multi-layer perceptron (MLP)
- **NLP Data**: Text CNN with embeddings
- **Vision Data**: Convolutional neural network (CNN)

## Reproducibility

To ensure reproducible results:

1. **Fixed Seeds**: Random seed set to 42 by default
2. **Deterministic Operations**: PyTorch deterministic mode
3. **Configuration Files**: All settings in YAML files
4. **Result Logging**: Complete experiment history saved

## Academic Use

This project is designed for:
- **Research Reproducibility**: Reproduce paper results
- **Further Research**: Extend and modify for new experiments
- **Educational Purposes**: Learn about federated learning and differential privacy
- **Academic Submission**: Publication-ready code and results

## Future Enhancements

Potential improvements:
- Support for more datasets
- Additional aggregation methods
- Advanced privacy accounting (RDP)
- Distributed training support
- Real-time monitoring dashboard

## Citation

If you use this code, please cite the original research paper. See `CITATION.md` for details.

## License

This project is provided for research purposes. Please refer to the original paper for licensing information.

