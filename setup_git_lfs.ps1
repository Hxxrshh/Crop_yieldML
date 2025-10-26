# 🚀 Git LFS Setup Script for Deployment
# This script sets up Git LFS for your trained models

Write-Host "🚀 Setting up Git LFS for Model Deployment..." -ForegroundColor Green
Write-Host ""

# Check if Git LFS is installed
Write-Host "Step 1: Checking Git LFS installation..." -ForegroundColor Yellow
try {
    $lfsVersion = git lfs version 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  ✅ Git LFS is installed: $lfsVersion" -ForegroundColor Green
    } else {
        throw "Git LFS not found"
    }
} catch {
    Write-Host "  ❌ Git LFS is NOT installed!" -ForegroundColor Red
    Write-Host ""
    Write-Host "📥 Please install Git LFS:" -ForegroundColor Yellow
    Write-Host "  1. Download from: https://git-lfs.github.com/" -ForegroundColor White
    Write-Host "  2. Run the installer" -ForegroundColor White
    Write-Host "  3. Run this script again" -ForegroundColor White
    Write-Host ""
    exit 1
}
Write-Host ""

# Navigate to project directory
Set-Location "d:\sih2"

# Initialize Git LFS
Write-Host "Step 2: Initializing Git LFS..." -ForegroundColor Yellow
git lfs install
Write-Host "  ✅ Git LFS initialized" -ForegroundColor Green
Write-Host ""

# Track model files
Write-Host "Step 3: Tracking model files with LFS..." -ForegroundColor Yellow
git lfs track "models/*.pkl"
git lfs track "preprocessed_data/*.pkl"
git lfs track "*.pkl"
Write-Host "  ✅ Model files tracked" -ForegroundColor Green
Write-Host ""

# Show tracked files
Write-Host "Step 4: Verifying tracked files..." -ForegroundColor Yellow
$tracked = git lfs track
Write-Host "$tracked" -ForegroundColor Gray
Write-Host ""

# Check model files exist
Write-Host "Step 5: Checking model files..." -ForegroundColor Yellow
$modelFiles = @(
    "models\best_tabular_model.pkl",
    "models\feature_importance.csv",
    "preprocessed_data\scaler.pkl",
    "preprocessed_data\label_encoders.pkl",
    "preprocessed_data\feature_names.txt"
)

$allPresent = $true
$totalSize = 0
foreach ($file in $modelFiles) {
    if (Test-Path $file) {
        $size = (Get-Item $file).Length
        $sizeMB = [math]::Round($size / 1MB, 2)
        $totalSize += $size
        Write-Host "  ✅ $file ($sizeMB MB)" -ForegroundColor Green
    } else {
        Write-Host "  ❌ $file - MISSING!" -ForegroundColor Red
        $allPresent = $false
    }
}

$totalSizeMB = [math]::Round($totalSize / 1MB, 2)
Write-Host ""
Write-Host "  📦 Total model size: $totalSizeMB MB" -ForegroundColor Cyan
Write-Host ""

if (-not $allPresent) {
    Write-Host "⚠️  Some model files are missing!" -ForegroundColor Yellow
    Write-Host "   Run: python train_tabular_model.py" -ForegroundColor White
    Write-Host ""
}

# Check GitHub LFS limits
Write-Host "Step 6: GitHub LFS Limits Check..." -ForegroundColor Yellow
if ($totalSizeMB -le 1000) {
    Write-Host "  ✅ Models fit within GitHub LFS free tier (1 GB)" -ForegroundColor Green
} else {
    Write-Host "  ⚠️  Models exceed free tier, consider paid plan" -ForegroundColor Yellow
}
Write-Host ""

# Add and stage files
Write-Host "Step 7: Staging files for commit..." -ForegroundColor Yellow
git add .gitattributes
git add .gitignore
Write-Host "  ✅ Configuration files staged" -ForegroundColor Green
Write-Host ""

Write-Host "=" * 60 -ForegroundColor Cyan
Write-Host "📊 SUMMARY" -ForegroundColor Cyan
Write-Host "=" * 60 -ForegroundColor Cyan
Write-Host ""

Write-Host "✅ Git LFS is configured and ready!" -ForegroundColor Green
Write-Host "✅ Model files are tracked" -ForegroundColor Green
Write-Host "✅ Total size: $totalSizeMB MB" -ForegroundColor Green
Write-Host ""

Write-Host "📋 Next Steps:" -ForegroundColor Yellow
Write-Host "  1. Stage all files:" -ForegroundColor White
Write-Host "     git add ." -ForegroundColor Cyan
Write-Host ""
Write-Host "  2. Commit changes:" -ForegroundColor White
Write-Host "     git commit -m 'Add models with Git LFS'" -ForegroundColor Cyan
Write-Host ""
Write-Host "  3. Create GitHub repo (if not done):" -ForegroundColor White
Write-Host "     https://github.com/new" -ForegroundColor Cyan
Write-Host ""
Write-Host "  4. Add remote and push:" -ForegroundColor White
Write-Host "     git remote add origin https://github.com/YOUR_USERNAME/crop-yield-prediction.git" -ForegroundColor Cyan
Write-Host "     git branch -M main" -ForegroundColor Cyan
Write-Host "     git push -u origin main" -ForegroundColor Cyan
Write-Host ""

Write-Host "  5. Verify on GitHub:" -ForegroundColor White
Write-Host "     - Check if models show 'Stored with Git LFS'" -ForegroundColor Gray
Write-Host ""

Write-Host "📖 Full guide: DEPLOYMENT_WITH_MODELS.md" -ForegroundColor Cyan
Write-Host ""
Write-Host "🎉 Setup complete! Ready to deploy!" -ForegroundColor Green
