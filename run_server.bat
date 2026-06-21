@echo off
rem Activate virtual environment and start Flask server
call venv\Scripts\activate
if %errorlevel% neq 0 (
    echo Failed to activate virtual environment.
    exit /b 1
)
echo Starting Flask server...
python -u app\app.py
