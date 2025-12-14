# 대용량 파일 문제 해결 가이드

GitHub는 100MB 이상의 파일을 허용하지 않습니다. 대용량 데이터셋 파일들을 제거해야 합니다.

## 해결 방법

### 방법 1: PowerShell에서 직접 실행 (권장)

PowerShell을 관리자 권한으로 실행하고 다음 명령어를 순서대로 실행하세요:

```powershell
# 1. Lock 파일 강제 제거
Remove-Item -Force .git\index.lock -ErrorAction SilentlyContinue

# 2. 모든 Git 프로세스 종료
Get-Process | Where-Object {$_.ProcessName -like "*git*"} | Stop-Process -Force -ErrorAction SilentlyContinue

# 3. 잠시 대기
Start-Sleep -Seconds 3

# 4. 대용량 파일/폴더를 Git에서 제거 (로컬 파일은 유지)
git rm -r --cached src/datasets/NLP_Large_Movie_dataset_aclImdb_v1/
git rm -r --cached src/datasets/cifar-10-python/
git rm -r --cached src/datasets/archive_credit_card_fraud_detection_dataset2023/
git rm -r --cached src/datasets/archive_daiabet/
git rm -r --cached src/datasets/breast+cancer+wisconsin+diagnostic/
git rm --cached src/datasets/*.tar.gz
git rm --cached src/datasets/*.zip

# 5. .gitignore 확인 (이미 대용량 파일들이 추가되어 있음)
git add .gitignore .gitattributes

# 6. 소스 코드만 추가
git add src/datasets/*.py
git add src/
git add experiments/
git add scripts/
git add *.md *.txt *.py setup.py

# 7. 커밋
git commit -m "Initial commit: ADP-FL project (code only, large datasets excluded)"

# 8. 강제 푸시
git push -u origin main --force
```

### 방법 2: 새로운 저장소로 시작

만약 위 방법이 작동하지 않으면, 완전히 새로 시작:

```powershell
# 1. .git 폴더 삭제
Remove-Item -Recurse -Force .git

# 2. Git 초기화
git init

# 3. 원격 저장소 추가
git remote add origin https://YOUR_TOKEN@github.com/subaekpark/aisecurity2.git

# 4. .gitignore 확인 (대용량 파일 제외)
git add .gitignore .gitattributes

# 5. 소스 코드만 추가 (대용량 파일 제외)
git add src/datasets/*.py
git add src/federated_learning/
git add src/privacy/
git add src/models/
git add src/utils/
git add experiments/
git add scripts/
git add *.md *.txt setup.py

# 6. 커밋
git commit -m "Initial commit: ADP-FL project"

# 7. 브랜치 이름 설정
git branch -M main

# 8. 푸시
git push -u origin main --force
```

## 확인 사항

푸시 전에 다음을 확인하세요:

```powershell
# 대용량 파일이 포함되어 있는지 확인
git ls-files | Select-String -Pattern "\.tar\.gz|\.zip" | Measure-Object

# 결과가 0이어야 합니다
```

## 대용량 파일 위치

다음 파일/폴더는 GitHub에 업로드하지 않습니다:
- `src/datasets/*.tar.gz` (CIFAR-10, NLP 데이터셋)
- `src/datasets/*.zip` (다양한 데이터셋 압축 파일)
- `src/datasets/NLP_Large_Movie_dataset_aclImdb_v1/` (약 10만 개의 텍스트 파일)
- `src/datasets/cifar-10-python/` (CIFAR-10 이미지 데이터)
- `src/datasets/archive_credit_card_fraud_detection_dataset2023/` (143MB)
- `src/datasets/archive_daiabet/`
- `src/datasets/breast+cancer+wisconsin+diagnostic/`

이 파일들은 로컬에 유지되지만 Git에는 추적되지 않습니다.

## 참고

- 실제 데이터는 `src/datasets/data/` 폴더에 있으며, 이 폴더는 `.gitignore`에 의해 제외됩니다
- 코드만 GitHub에 업로드되며, 데이터는 별도로 관리해야 합니다
- README에 데이터 다운로드 방법을 명시하는 것이 좋습니다

