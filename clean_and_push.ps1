# Clean and push script for GitHub
# Run: .\clean_and_push.ps1

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "GitHub Push Preparation Script" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 1. Remove lock file
Write-Host "1. Removing lock file..." -ForegroundColor Yellow
Remove-Item -Force .git\index.lock -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2

# 2. Stop Git processes
Write-Host "2. Stopping Git processes..." -ForegroundColor Yellow
Get-Process | Where-Object {$_.ProcessName -like "*git*"} | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2

# 3. Remove large files from Git
Write-Host "3. Removing large files from Git..." -ForegroundColor Yellow
git rm -r --cached src/datasets/NLP_Large_Movie_dataset_aclImdb_v1/ 2>&1 | Out-Null
git rm -r --cached src/datasets/cifar-10-python/ 2>&1 | Out-Null
git rm -r --cached src/datasets/archive_credit_card_fraud_detection_dataset2023/ 2>&1 | Out-Null
git rm -r --cached src/datasets/archive_daiabet/ 2>&1 | Out-Null
git rm -r --cached src/datasets/breast+cancer+wisconsin+diagnostic/ 2>&1 | Out-Null
git rm --cached src/datasets/*.tar.gz 2>&1 | Out-Null
git rm --cached src/datasets/*.zip 2>&1 | Out-Null
Write-Host "   Done" -ForegroundColor Green

# 4. Add source code only
Write-Host "4. Adding source code..." -ForegroundColor Yellow
git add .gitignore .gitattributes
git add src/datasets/*.py
git add src/federated_learning/
git add src/privacy/
git add src/models/
git add src/utils/
git add experiments/
git add scripts/
git add *.md *.txt setup.py upload*.ps1 clean_and_push.ps1
Write-Host "   Done" -ForegroundColor Green

# 5. Check for large files
Write-Host "5. Checking for large files..." -ForegroundColor Yellow
$largeFiles = git ls-files | Select-String -Pattern "\.tar\.gz|\.zip|NLP_Large_Movie|cifar-10-python|archive_credit"
if ($largeFiles) {
    Write-Host "   Warning: Large files still detected!" -ForegroundColor Red
    $largeFiles | Select-Object -First 10
} else {
    Write-Host "   OK: No large files" -ForegroundColor Green
}

# 6. Commit
Write-Host "6. Creating commit..." -ForegroundColor Yellow
git commit -m "Initial commit: ADP-FL project (code only, large datasets excluded)"
if ($LASTEXITCODE -eq 0) {
    Write-Host "   Commit successful" -ForegroundColor Green
} else {
    Write-Host "   Warning: Commit failed" -ForegroundColor Yellow
}

# 7. Push
Write-Host "7. Pushing to GitHub..." -ForegroundColor Yellow
git push -u origin main --force

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "Upload Complete!" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "Repository: https://github.com/subaekpark/aisecurity2" -ForegroundColor Cyan
} else {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Red
    Write-Host "Push Failed" -ForegroundColor Red
    Write-Host "========================================" -ForegroundColor Red
    Write-Host "Please check FIX_LARGE_FILES.md for manual steps" -ForegroundColor Yellow
}
