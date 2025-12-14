# GitHub 업로드 스크립트
# PowerShell에서 실행: .\upload_to_github.ps1

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "GitHub 업로드 스크립트" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Lock 파일 제거
Write-Host "1. Lock 파일 확인 및 제거..." -ForegroundColor Yellow
if (Test-Path ".git\index.lock") {
    Write-Host "   Lock 파일 발견, 제거 시도..." -ForegroundColor Yellow
    try {
        Remove-Item -Force ".git\index.lock" -ErrorAction Stop
        Write-Host "   Lock 파일 제거 완료" -ForegroundColor Green
    } catch {
        Write-Host "   경고: Lock 파일을 제거할 수 없습니다. 다른 Git 프로세스가 실행 중일 수 있습니다." -ForegroundColor Red
        Write-Host "   모든 Git 프로세스를 종료한 후 다시 시도하세요." -ForegroundColor Red
        exit 1
    }
}

# Git 사용자 정보 확인
Write-Host "2. Git 사용자 정보 확인..." -ForegroundColor Yellow
$userName = git config user.name
$userEmail = git config user.email

if (-not $userName -or -not $userEmail) {
    Write-Host "   Git 사용자 정보가 설정되지 않았습니다." -ForegroundColor Yellow
    $userName = Read-Host "   사용자 이름 입력"
    $userEmail = Read-Host "   이메일 입력"
    git config user.name $userName
    git config user.email $userEmail
    Write-Host "   사용자 정보 설정 완료" -ForegroundColor Green
} else {
    Write-Host "   사용자: $userName <$userEmail>" -ForegroundColor Green
}

# 파일 추가
Write-Host "3. 파일 추가 중..." -ForegroundColor Yellow
git add .
Write-Host "   파일 추가 완료" -ForegroundColor Green

# 커밋
Write-Host "4. 커밋 생성 중..." -ForegroundColor Yellow
$commitMessage = "Initial commit: Adaptive Privacy-Preserving Federated Learning (ADP-FL) project with real data experiments"
git commit -m $commitMessage
if ($LASTEXITCODE -eq 0) {
    Write-Host "   커밋 완료" -ForegroundColor Green
} else {
    Write-Host "   경고: 커밋 실패 (이미 커밋되었거나 변경사항이 없을 수 있습니다)" -ForegroundColor Yellow
}

# 원격 저장소 확인
Write-Host "5. 원격 저장소 확인..." -ForegroundColor Yellow
$remote = git remote get-url origin 2>$null
if (-not $remote) {
    Write-Host "   원격 저장소 추가 중..." -ForegroundColor Yellow
    git remote add origin https://github.com/subaekpark/aisecurity2.git
    Write-Host "   원격 저장소 추가 완료" -ForegroundColor Green
} else {
    Write-Host "   원격 저장소: $remote" -ForegroundColor Green
}

# 브랜치 확인
Write-Host "6. 브랜치 확인..." -ForegroundColor Yellow
git branch -M main
Write-Host "   브랜치: main" -ForegroundColor Green

# 푸시
Write-Host "7. GitHub에 푸시 중..." -ForegroundColor Yellow
Write-Host "   (인증이 필요할 수 있습니다)" -ForegroundColor Yellow
git push -u origin main

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "업로드 완료!" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "저장소 URL: https://github.com/subaekpark/aisecurity2" -ForegroundColor Cyan
} else {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Red
    Write-Host "푸시 실패" -ForegroundColor Red
    Write-Host "========================================" -ForegroundColor Red
    Write-Host "인증 오류일 수 있습니다. 다음을 확인하세요:" -ForegroundColor Yellow
    Write-Host "1. GitHub Personal Access Token 생성" -ForegroundColor Yellow
    Write-Host "2. 또는 SSH 키 설정" -ForegroundColor Yellow
    Write-Host "자세한 내용은 GITHUB_UPLOAD_GUIDE.md를 참조하세요." -ForegroundColor Yellow
}



