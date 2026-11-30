@echo off
echo ===================================================
echo   Starting JEV Job Hunter & Application Portal
echo   Tailored for Vinayak Gangan (Operations Leader)
echo ===================================================
cd /d "%~dp0"

if exist ".venv\Scripts\python.exe" (
    echo Launching FastAPI server on http://127.0.0.1:8000 ...
    start http://127.0.0.1:8000
    ".venv\Scripts\python.exe" -m uvicorn backend.app:app --host 127.0.0.1 --port 8000 --reload
) else (
    echo Virtual environment not found. Please run setup.
    pause
)
