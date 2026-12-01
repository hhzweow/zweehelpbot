@echo off
chcp 65001 >nul
python --version
if errorlevel 1 (
  echo Python topilmadi. Python 3.10+ o'rnating.
  pause
  exit /b 1
)
if not exist .env copy .env.example .env
python -m pip install -r requirements.txt
python main.py
pause
