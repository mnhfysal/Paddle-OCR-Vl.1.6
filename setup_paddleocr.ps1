$ErrorActionPreference = "Stop"
$SetupDir = "C:\Users\Fate\paddleocr-vl"
$PythonVersion = "3.11.9"
$PythonInstaller = "python-$PythonVersion-amd64.exe"
$PythonDownloadUrl = "https://www.python.org/ftp/python/$PythonVersion/$PythonInstaller"
$PythonInstallPath = "C:\Python311"

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "   PaddleOCR VL 1.6 Setup Script" -ForegroundColor Cyan
Write-Host "   GPU: NVIDIA RTX 3070 | CUDA 13.2" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan

# Step 1: Install Python 3.11
Write-Host "[Step 1/5] Checking / Installing Python 3.11..." -ForegroundColor Yellow
$pythonExe = "$PythonInstallPath\python.exe"
if (Test-Path $pythonExe) {
    Write-Host "  Python already installed at $PythonInstallPath" -ForegroundColor Green
} else {
    Write-Host "  Downloading Python $PythonVersion..." -ForegroundColor White
    $installerPath = "$env:TEMP\$PythonInstaller"
    Invoke-WebRequest -Uri $PythonDownloadUrl -OutFile $installerPath -UseBasicParsing
    Write-Host "  Installing Python silently..." -ForegroundColor White
    Start-Process -FilePath $installerPath -ArgumentList "/quiet", "InstallAllUsers=0", "TargetDir=$PythonInstallPath", "PrependPath=1", "Include_pip=1", "Include_test=0", "Include_launcher=1" -Wait -NoNewWindow
    Write-Host "  Python $PythonVersion installed!" -ForegroundColor Green
}

$env:PATH = "$PythonInstallPath;$PythonInstallPath\Scripts;" + $env:PATH
$pyVer = & "$pythonExe" --version 2>&1
Write-Host "  Detected: $pyVer" -ForegroundColor Green

# Step 2: Create Virtual Environment
Write-Host "[Step 2/5] Creating virtual environment..." -ForegroundColor Yellow
if (-not (Test-Path $SetupDir)) {
    New-Item -ItemType Directory -Force -Path $SetupDir | Out-Null
}
$venvPath = "$SetupDir\venv"
if (-not (Test-Path "$venvPath\Scripts\python.exe")) {
    & "$pythonExe" -m venv $venvPath
    Write-Host "  Virtual environment created at $venvPath" -ForegroundColor Green
} else {
    Write-Host "  Virtual environment already exists, skipping." -ForegroundColor Green
}

$venvPython = "$venvPath\Scripts\python.exe"

# Step 3: Upgrade pip
Write-Host "[Step 3/5] Upgrading pip inside venv..." -ForegroundColor Yellow
& "$venvPython" -m pip install --upgrade pip
Write-Host "  pip upgraded!" -ForegroundColor Green

# Step 4: Install PaddlePaddle GPU
Write-Host "[Step 4/5] Installing PaddlePaddle GPU (CUDA 12.6 wheel)..." -ForegroundColor Yellow
& "$venvPython" -m pip install paddlepaddle-gpu==3.0.0 -i https://www.paddlepaddle.org.cn/packages/stable/cu126/
Write-Host "  PaddlePaddle GPU installed!" -ForegroundColor Green

# Step 5: Install PaddleOCR with doc-parser extras
Write-Host "[Step 5/5] Installing PaddleOCR VL 1.6..." -ForegroundColor Yellow
& "$venvPython" -m pip install -U "paddleocr[doc-parser]"
Write-Host "  PaddleOCR VL 1.6 installed!" -ForegroundColor Green

Write-Host "============================================================" -ForegroundColor Green
Write-Host "   SETUP COMPLETE!" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Green
Write-Host ""
Write-Host "  Virtual env : $venvPath"
Write-Host "  Python exe  : $venvPath\Scripts\python.exe"
Write-Host ""
Write-Host "  To activate:"
Write-Host "    $venvPath\Scripts\Activate.ps1"
Write-Host ""
Write-Host "  To test (after activating):"
Write-Host "    python -c `"from paddleocr import PaddleOCR; print('PaddleOCR VL 1.6 Ready!')`""
