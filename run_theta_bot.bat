@echo off
title Theta Discord Bot
echo Starting Theta - Frostline Internal Assistant Bot...
echo.

REM Check if Python is installed
where python >nul 2>nul
if %ERRORLEVEL% neq 0 (
    echo Python is not installed or not in PATH. Please install Python 3.8 or higher.
    echo Press any key to exit...
    pause >nul
    exit /b 1
)

REM Check if virtual environment exists and activate it
if exist venv\Scripts\activate.bat (
    echo Activating virtual environment...
    call venv\Scripts\activate.bat
) else (
    echo No virtual environment found, using system Python.
)

REM Check for required packages
echo Checking dependencies...
pip install -r requirements.txt

echo.
echo ========================================
echo Theta Bot is starting...
echo Press Ctrl+C to stop the bot
echo ========================================
echo.

:startbot
python Main.py

REM If the bot crashes, offer to restart
if %ERRORLEVEL% neq 0 (
    echo.
    echo The bot has stopped with error code %ERRORLEVEL%
    echo.
    choice /C YN /M "Do you want to restart the bot?"
    if %ERRORLEVEL% equ 1 (
        echo Restarting bot...
        goto startbot
    ) else (
        echo Exiting...
        exit /b 0
    )
)

echo.
echo Bot has stopped. Press any key to exit...
pause >nul
