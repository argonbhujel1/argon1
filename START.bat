@echo off
cd /d "%~dp0"
echo Installing packages...
python -m pip install -r requirements.txt
if errorlevel 1 py -m pip install -r requirements.txt
echo.
echo Starting server (Neon DB if .env has DATABASE_URL)...
python run.py
if errorlevel 1 py run.py
pause
