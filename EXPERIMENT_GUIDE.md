# 실험 실행 가이드

이 가이드는 `src/datasets/data/` 폴더의 실제 데이터를 사용하여 논문의 실험 결과를 재현하는 방법을 설명합니다.

## 실험 실행 방법

### 1. 개별 도메인 실험 실행

각 도메인별로 실험을 실행할 수 있습니다:

```bash
# 의료 도메인
python experiments/run_real_data_experiments.py --domains medical --num_rounds 50 --num_clients 10

# 금융 도메인
python experiments/run_real_data_experiments.py --domains financial --num_rounds 50 --num_clients 10

# NLP 도메인
python experiments/run_real_data_experiments.py --domains nlp --num_rounds 50 --num_clients 10

# 비전 도메인
python experiments/run_real_data_experiments.py --domains vision --num_rounds 50 --num_clients 10
```

### 2. 모든 도메인 일괄 실행

모든 도메인에 대해 실험을 실행:

```bash
python experiments/run_real_data_experiments.py --domains all --num_rounds 50 --num_clients 10
```

### 3. 논문 설정과 동일하게 실행

논문의 실험 설정(100 라운드, 10 클라이언트)과 동일하게 실행:

```bash
python experiments/run_real_data_experiments.py --domains all --num_rounds 100 --num_clients 10
```

## 결과 확인

### 1. JSON 결과 파일

실험 결과는 다음 파일에 저장됩니다:
- `results/real_data_results.json` - 상세 실험 결과 (JSON 형식)
- `results/experiment_results.json` - 기본 실험 결과

### 2. 시각화

다음 플롯이 자동으로 생성됩니다:
- `results/{domain}_training_history.png` - 각 도메인의 학습 곡선
- `results/privacy_utility_tradeoff.png` - 프라이버시-유틸리티 트레이드오프

### 3. 리포트 생성

비교 리포트를 생성:

```bash
python experiments/compare_results.py
```

이 명령은 다음 리포트를 생성합니다:
- `results/comparison_summary.md` - 논문 결과와의 비교 리포트

## 데이터셋 위치

실제 데이터는 다음 위치에 있어야 합니다:

```
src/datasets/data/
├── medical/
│   ├── 1_diabetes.csv
│   ├── 2_1wdbc.data
│   └── 2_2wdbc.names
├── financial/
│   └── 1_creditcard_2023.csv
├── nlp/
│   └── train/
│       ├── pos/ (positive reviews)
│       └── neg/ (negative reviews)
└── vision/
    └── cifar-10-batches-py/
        ├── data_batch_1
        ├── data_batch_2
        ├── ...
        └── test_batch
```

## 논문 예상 결과

논문의 Section 3.1에 따르면 예상 결과는 다음과 같습니다:

| 도메인 | 예상 정확도 | 예상 범위 | 프라이버시 예산 (ε) |
|--------|-----------|----------|-------------------|
| Medical | 87.5% | 85.0-90.0% | 0.8 |
| Financial | 93.2% | 90.0-95.0% | 0.7 |
| NLP | 88.5% | 85.0-90.0% | 0.5 |
| Vision | 77.5% | 75.0-80.0% | 0.3 |

## 실험 파라미터 조정

### 빠른 테스트 (빠른 실행)

```bash
python experiments/run_real_data_experiments.py --domains medical --num_rounds 20 --num_clients 5
```

### 논문 재현 (정확한 재현)

```bash
python experiments/run_real_data_experiments.py --domains all --num_rounds 100 --num_clients 10
```

### 하이퍼파라미터 조정

설정 파일을 수정하여 하이퍼파라미터를 조정할 수 있습니다:
- `experiments/configs/paper_config.yaml` - 논문 설정
- `experiments/configs/default_config.yaml` - 기본 설정

## 문제 해결

### 1. 데이터를 찾을 수 없음

데이터 로더는 다음 순서로 데이터를 찾습니다:
1. 지정된 경로
2. `src/datasets/data/{domain}/` 폴더
3. 합성 데이터 생성 (fallback)

### 2. 메모리 부족

배치 크기를 줄이거나 클라이언트 수를 줄이세요:
```bash
# config 파일에서 batch_size를 16으로 줄임
```

### 3. 실행 시간이 너무 김

라운드 수를 줄이세요:
```bash
python experiments/run_real_data_experiments.py --domains medical --num_rounds 20
```

## 결과 해석

### 정확도가 논문보다 낮은 경우

다음 요인을 확인하세요:
1. **라운드 수**: 더 많은 라운드가 필요할 수 있습니다 (100+)
2. **클라이언트 수**: 논문과 동일한 클라이언트 수 사용
3. **데이터셋 크기**: 실제 데이터셋이 논문과 다를 수 있습니다
4. **모델 아키텍처**: 논문에서 사용한 모델과 다를 수 있습니다

### 프라이버시 예산이 논문과 다른 경우

프라이버시 예산은 적응형으로 할당되므로 약간의 차이는 정상입니다. 
대략적인 범위 내에 있으면 정상입니다.

## 추가 분석

### 학습 곡선 분석

생성된 `{domain}_training_history.png` 파일을 확인하여:
- 학습이 수렴하는지 확인
- 오버피팅이 발생하는지 확인
- 더 많은 라운드가 필요한지 판단

### 프라이버시-유틸리티 트레이드오프

`privacy_utility_tradeoff.png`를 확인하여:
- 프라이버시 예산과 정확도의 관계 분석
- 최적의 프라이버시-유틸리티 균형점 찾기

## 다음 단계

1. 모든 도메인 실험 완료 확인
2. 결과 비교 리포트 생성 및 검토
3. 필요시 하이퍼파라미터 튜닝
4. 논문과의 차이점 분석 및 개선



