@echo off
:: Handwritten Digit Recognizer Launcher
:: Double-click this file in Windows Explorer to run the app.

cd /d "%~dp0"

:: Check if required packages are installed; install if missing
python -c "import numpy, PIL, sklearn" 2>nul
if errorlevel 1 (
    echo Installing required packages...
    pip install -r requirements.txt
    echo.
)

:: Launch the app (pythonw = no console window)
start "" pythonw digit_recognizer.py
