# 🧹 GitHub Preparation Script
# This script prepares your project for GitHub deployment

Write-Host "🚀 Preparing Crop Yield Prediction Project for GitHub..." -ForegroundColor Green
Write-Host ""

# Navigate to project directory
$projectPath = "d:\sih2"
Set-Location $projectPath

Write-Host "📂 Project Directory: $projectPath" -ForegroundColor Cyan
Write-Host ""

# Step 1: Clean up debug/test files
Write-Host "Step 1: Cleaning up debug and test files..." -ForegroundColor Yellow
$debugFiles = @(
    "debug_features.py",
    "deep_debug.py",
    "test_dashboard_exact.py",
    "test_pandas_columns.py",
    "test_preprocessing.py",
    "verify_preprocessing.py",
    "dashboard_fixed.py",
    "dashboard_test.py"
)

$removed = 0
foreach ($file in $debugFiles) {
    if (Test-Path $file) {
        Remove-Item $file -Force
        Write-Host "  ✅ Removed: $file" -ForegroundColor Green
        $removed++
    }
}
if ($removed -eq 0) {
    Write-Host "  ℹ️  No debug files found to remove" -ForegroundColor Gray
}
Write-Host ""

# Step 2: Clean up redundant documentation
Write-Host "Step 2: Cleaning up redundant documentation..." -ForegroundColor Yellow
$redundantDocs = @(
    "FEATURE_NAMES_FIX.md",
    "PROJECT_STATUS.md",
    "crop_yield_analysis.txt",
    "run.md"
)

$removed = 0
foreach ($file in $redundantDocs) {
    if (Test-Path $file) {
        Remove-Item $file -Force
        Write-Host "  ✅ Removed: $file" -ForegroundColor Green
        $removed++
    }
}
if ($removed -eq 0) {
    Write-Host "  ℹ️  No redundant docs found to remove" -ForegroundColor Gray
}
Write-Host ""

# Step 3: Check Git status
Write-Host "Step 3: Checking Git status..." -ForegroundColor Yellow
if (Test-Path ".git") {
    Write-Host "  ✅ Git repository already initialized" -ForegroundColor Green
} else {
    Write-Host "  ⚠️  Git not initialized. Run: git init" -ForegroundColor Red
}
Write-Host ""

# Step 4: Verify .gitignore
Write-Host "Step 4: Verifying .gitignore..." -ForegroundColor Yellow
if (Test-Path ".gitignore") {
    Write-Host "  ✅ .gitignore exists" -ForegroundColor Green
    $gitignoreSize = (Get-Item ".gitignore").Length
    Write-Host "  ℹ️  Size: $gitignoreSize bytes" -ForegroundColor Gray
} else {
    Write-Host "  ❌ .gitignore missing!" -ForegroundColor Red
}
Write-Host ""

# Step 5: Check for large files that should be ignored
Write-Host "Step 5: Checking for large files..." -ForegroundColor Yellow
$largeFiles = @()
$largeFiles += Get-ChildItem -Path "models" -Filter "*.pkl" -ErrorAction SilentlyContinue
$largeFiles += Get-ChildItem -Path "preprocessed_data" -Filter "*.pkl" -ErrorAction SilentlyContinue
$largeFiles += Get-ChildItem -Path "preprocessed_data" -Filter "*.csv" -ErrorAction SilentlyContinue
$largeFiles += Get-ChildItem -Path "datasets" -Filter "*.csv" -ErrorAction SilentlyContinue

if ($largeFiles.Count -gt 0) {
    Write-Host "  ℹ️  Found $($largeFiles.Count) large files (will be ignored by .gitignore):" -ForegroundColor Cyan
    foreach ($file in $largeFiles | Select-Object -First 5) {
        $sizeMB = [math]::Round($file.Length / 1MB, 2)
        Write-Host "    - $($file.Name) ($sizeMB MB)" -ForegroundColor Gray
    }
    if ($largeFiles.Count -gt 5) {
        Write-Host "    ... and $($largeFiles.Count - 5) more files" -ForegroundColor Gray
    }
} else {
    Write-Host "  ✅ No large files found" -ForegroundColor Green
}
Write-Host ""

# Step 6: Check essential files
Write-Host "Step 6: Verifying essential files..." -ForegroundColor Yellow
$essentialFiles = @{
    "app.py" = "Main dashboard"
    "api.py" = "REST API"
    "requirements.txt" = "Dependencies"
    "README.md" = "Project documentation"
    "API_DOCS.md" = "API documentation"
    "FEATURES.md" = "Features documentation"
}

$allPresent = $true
foreach ($file in $essentialFiles.Keys) {
    if (Test-Path $file) {
        Write-Host "  ✅ $file - $($essentialFiles[$file])" -ForegroundColor Green
    } else {
        Write-Host "  ❌ $file - MISSING!" -ForegroundColor Red
        $allPresent = $false
    }
}
Write-Host ""

# Step 7: Create models package
Write-Host "Step 7: Creating models package for GitHub Release..." -ForegroundColor Yellow
$modelFiles = @(
    "models\best_tabular_model.pkl",
    "models\feature_importance.csv",
    "preprocessed_data\scaler.pkl",
    "preprocessed_data\label_encoders.pkl",
    "preprocessed_data\feature_names.txt"
)

$missingFiles = @()
foreach ($file in $modelFiles) {
    if (-not (Test-Path $file)) {
        $missingFiles += $file
    }
}

if ($missingFiles.Count -eq 0) {
    try {
        Compress-Archive -Path $modelFiles -DestinationPath "models_v1.0.0.zip" -Force
        $zipSize = [math]::Round((Get-Item "models_v1.0.0.zip").Length / 1MB, 2)
        Write-Host "  ✅ Created: models_v1.0.0.zip ($zipSize MB)" -ForegroundColor Green
        Write-Host "  ℹ️  Upload this file to GitHub Releases" -ForegroundColor Cyan
    } catch {
        Write-Host "  ❌ Failed to create zip: $($_.Exception.Message)" -ForegroundColor Red
    }
} else {
    Write-Host "  ⚠️  Cannot create package, missing files:" -ForegroundColor Yellow
    foreach ($file in $missingFiles) {
        Write-Host "    - $file" -ForegroundColor Gray
    }
}
Write-Host ""

# Step 8: Summary
Write-Host "=" * 60 -ForegroundColor Cyan
Write-Host "📊 SUMMARY" -ForegroundColor Cyan
Write-Host "=" * 60 -ForegroundColor Cyan
Write-Host ""

if ($allPresent) {
    Write-Host "✅ All essential files present" -ForegroundColor Green
} else {
    Write-Host "⚠️  Some essential files are missing" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "📋 Next Steps:" -ForegroundColor Yellow
Write-Host "  1. Initialize Git (if not done): git init" -ForegroundColor White
Write-Host "  2. Stage files: git add ." -ForegroundColor White
Write-Host "  3. Commit: git commit -m 'Initial commit'" -ForegroundColor White
Write-Host "  4. Create GitHub repository" -ForegroundColor White
Write-Host "  5. Push: git push -u origin main" -ForegroundColor White
Write-Host "  6. Create Release and upload models_v1.0.0.zip" -ForegroundColor White
Write-Host ""

Write-Host "📖 Full guide: GITHUB_DEPLOYMENT_GUIDE.md" -ForegroundColor Cyan
Write-Host ""
Write-Host "🎉 Preparation complete!" -ForegroundColor Green
