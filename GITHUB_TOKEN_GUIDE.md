# GitHub Personal Access Token 생성 가이드

GitHub에 코드를 푸시하기 위해 Personal Access Token을 생성하는 방법입니다.

## 단계별 가이드

### 1단계: GitHub에 로그인
1. 웹 브라우저에서 https://github.com 접속
2. GitHub 계정으로 로그인 (subaekpark 계정)

### 2단계: 토큰 설정 페이지로 이동
1. 우측 상단 프로필 아이콘 클릭
2. **Settings** 클릭
3. 왼쪽 사이드바에서 맨 아래로 스크롤
4. **Developer settings** 클릭
5. **Personal access tokens** 클릭
6. **Tokens (classic)** 또는 **Fine-grained tokens** 선택

**직접 링크**: https://github.com/settings/tokens

### 3단계: 새 토큰 생성
#### 방법 A: Classic Token (권장, 간단함)
1. **Generate new token** 클릭
2. **Generate new token (classic)** 선택
3. GitHub 비밀번호 입력 요청 시 입력

#### 방법 B: Fine-grained Token (더 세밀한 제어)
1. **Generate new token** 클릭
2. **Generate new token (fine-grained)** 선택

### 4단계: 토큰 설정
#### Classic Token 설정:
1. **Note**: 토큰 설명 입력 (예: "aisecurity2 project upload")
2. **Expiration**: 만료 기간 선택
   - 30 days (30일)
   - 60 days (60일)
   - 90 days (90일)
   - Custom (사용자 지정)
   - No expiration (만료 없음) - **주의**: 보안상 권장하지 않음
3. **Select scopes**: 필요한 권한 선택
   - ✅ **repo** (전체 저장소 접근) - **필수**
     - repo:status
     - repo_deployment
     - public_repo
     - repo:invite
     - security_events
   - ✅ **workflow** (GitHub Actions 사용 시)
   - 기타 필요한 권한 선택

#### Fine-grained Token 설정:
1. **Token name**: 토큰 이름 (예: "aisecurity2-token")
2. **Description**: 설명
3. **Expiration**: 만료 기간
4. **Repository access**: 
   - **All repositories** 또는
   - **Only select repositories** (특정 저장소만)
5. **Repository permissions**:
   - **Contents**: Read and write (필수)
   - **Metadata**: Read-only (자동 선택됨)
   - 기타 필요한 권한

### 5단계: 토큰 생성 및 복사
1. 페이지 하단의 **Generate token** 버튼 클릭
2. **중요**: 생성된 토큰이 한 번만 표시됩니다!
3. 토큰을 **즉시 복사**하여 안전한 곳에 저장
   - 예: `ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`
4. 토큰을 잃어버리면 다시 생성해야 합니다

### 6단계: 토큰 사용하기

#### Git 명령어로 푸시할 때:
```bash
# 원격 저장소 URL 설정
git remote set-url origin https://github.com/subaekpark/aisecurity2.git

# 푸시 시도
git push -u origin main

# Username: subaekpark 입력
# Password: 생성한 토큰을 입력 (비밀번호가 아님!)
```

#### 또는 URL에 토큰 포함:
```bash
git remote set-url origin https://[TOKEN]@github.com/subaekpark/aisecurity2.git
```

## 보안 주의사항

⚠️ **중요**:
1. **토큰을 절대 공개하지 마세요**
   - GitHub에 커밋하지 마세요
   - 공개 저장소에 업로드하지 마세요
   - 다른 사람과 공유하지 마세요

2. **토큰 관리**
   - 안전한 비밀번호 관리자에 저장
   - 정기적으로 토큰 갱신
   - 사용하지 않는 토큰은 삭제

3. **토큰 삭제 방법**
   - https://github.com/settings/tokens 접속
   - 삭제할 토큰 옆의 **Delete** 클릭

## 문제 해결

### "Authentication failed" 오류
- 토큰이 올바르게 복사되었는지 확인
- 토큰이 만료되지 않았는지 확인
- 올바른 권한(scope)이 선택되었는지 확인

### "Permission denied" 오류
- `repo` 권한이 선택되었는지 확인
- 저장소에 대한 접근 권한이 있는지 확인

### 토큰을 잃어버렸을 때
- 기존 토큰은 다시 볼 수 없습니다
- 새 토큰을 생성해야 합니다
- 기존 토큰은 삭제하는 것이 좋습니다

## 대안: SSH 키 사용

토큰 대신 SSH 키를 사용할 수도 있습니다:

1. SSH 키 생성:
```bash
ssh-keygen -t ed25519 -C "your_email@example.com"
```

2. 공개 키를 GitHub에 추가:
   - https://github.com/settings/keys
   - New SSH key 클릭
   - 공개 키 내용 붙여넣기

3. 원격 저장소 URL 변경:
```bash
git remote set-url origin git@github.com:subaekpark/aisecurity2.git
```

## 참고 링크

- Personal Access Tokens: https://github.com/settings/tokens
- GitHub 문서: https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/creating-a-personal-access-token
- SSH 키 설정: https://docs.github.com/en/authentication/connecting-to-github-with-ssh


