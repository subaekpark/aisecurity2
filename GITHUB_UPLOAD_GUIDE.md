# GitHub 업로드 가이드

프로젝트를 GitHub에 업로드하는 방법입니다.

## 방법 1: 명령어로 직접 실행 (권장)

PowerShell 또는 Git Bash에서 다음 명령어를 순서대로 실행하세요:

```bash
# 1. Lock 파일 제거 (다른 Git 프로세스가 실행 중이면 먼저 종료)
Remove-Item -Force .git\index.lock -ErrorAction SilentlyContinue

# 2. Git 사용자 정보 설정 (처음 한 번만)
git config user.name "subaekpark"
git config user.email "your-email@example.com"

# 3. 파일 추가
git add .

# 4. 커밋
git commit -m "Initial commit: Adaptive Privacy-Preserving Federated Learning (ADP-FL) project with real data experiments"

# 5. 원격 저장소 확인
git remote -v
# 만약 원격 저장소가 없다면:
git remote add origin https://github.com/subaekpark/aisecurity2.git

# 6. 브랜치 이름 확인 및 설정
git branch -M main

# 7. GitHub에 푸시
git push -u origin main
```

## 방법 2: GitHub Desktop 사용

1. GitHub Desktop 앱을 다운로드하고 설치
2. File > Add Local Repository 선택
3. `C:\dev\ai_security2` 폴더 선택
4. Commit 버튼 클릭
5. "Publish repository" 버튼 클릭
6. 저장소 이름: `aisecurity2`
7. "Keep this code private" 체크 해제 (공개 저장소)
8. Publish 클릭

## 방법 3: GitHub 웹사이트에서 직접 업로드

1. https://github.com/subaekpark/aisecurity2 접속
2. "uploading an existing file" 클릭
3. 프로젝트 폴더의 모든 파일을 드래그 앤 드롭
4. 커밋 메시지 입력: "Initial commit: ADP-FL project"
5. "Commit changes" 클릭

## 업로드 전 확인사항

### .gitignore 확인
다음 파일/폴더는 업로드되지 않습니다:
- `__pycache__/`
- `*.pyc`
- `venv/`, `env/`
- `results/` (실험 결과)
- `data/` (대용량 데이터)
- `.git/`

### 업로드할 주요 파일
- ✅ 소스 코드 (`src/`)
- ✅ 실험 스크립트 (`experiments/`)
- ✅ 설정 파일 (`requirements.txt`, `setup.py`)
- ✅ 문서 (`README.md`, `QUICKSTART.md` 등)
- ✅ 설정 파일들 (`experiments/configs/`)

### 업로드하지 않을 파일 (선택사항)
대용량 데이터 파일은 GitHub에 업로드하지 않는 것이 좋습니다:
- `src/datasets/data/` 폴더의 실제 데이터 파일들
- `results/` 폴더의 실험 결과

이 파일들은 `.gitignore`에 포함되어 있어 자동으로 제외됩니다.

## 문제 해결

### Lock 파일 오류
```bash
# 모든 Git 프로세스 종료 후
Remove-Item -Force .git\index.lock
```

### 인증 오류
GitHub에 푸시하려면 인증이 필요합니다:
1. Personal Access Token 생성: https://github.com/settings/tokens
2. 토큰으로 비밀번호 대신 사용

또는 SSH 키 사용:
```bash
git remote set-url origin git@github.com:subaekpark/aisecurity2.git
```

### 대용량 파일 오류
GitHub는 100MB 이상의 파일을 허용하지 않습니다. 
대용량 데이터 파일은 제외하세요.

## 업로드 후 확인

업로드가 완료되면 다음 URL에서 확인할 수 있습니다:
https://github.com/subaekpark/aisecurity2



