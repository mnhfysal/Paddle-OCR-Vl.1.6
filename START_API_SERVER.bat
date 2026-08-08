@echo off
setlocal
cd /d "%~dp0"

echo ============================================================
echo   PaddleOCR VL 1.6  ^|  Resume Intelligence API
echo ============================================================

set "VENV_PYTHON=C:\Users\Fate\paddleocr-vl\venv\Scripts\python.exe"

if not exist "%VENV_PYTHON%" (
    echo [ERROR] Python not found at %VENV_PYTHON%
    pause
    exit /b 1
)

echo Starting Server...
echo Waiting for API to become ready before opening browser...

:: Start a background PowerShell thread that polls the health endpoint every 1 second.
:: As soon as the API responds, it automatically opens the browser and exits.
start /b powershell -NoProfile -Command "while($true){ try{ $r=Invoke-WebRequest -Uri 'http://localhost:8000/health' -UseBasicParsing -ErrorAction Stop; if($r.StatusCode -eq 200) { Start-Process 'http://localhost:8000/docs'; break } } catch { Start-Sleep -Seconds 1 } }"

:: Start the server in the foreground so you can see all logs
"%VENV_PYTHON%" -m app.main

pause
