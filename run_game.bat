@echo off
echo Setting up Rock Paper Scissors Game...
echo.

:: Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Python is not installed or not in PATH.
    echo Please install Python from https://python.org
    pause
    exit /b 1
)

:: Create virtual environment
echo Creating virtual environment...
python -m venv game_env

:: Activate virtual environment
echo Activating virtual environment...
call game_env\Scripts\activate

:: Install Flask
echo Installing Flask...
pip install flask

:: Run the game
echo Starting the game...
python app.py

pause