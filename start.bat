@echo off
chcp 65001 >nul
title Silker Cat

echo ================================================
echo   Silker Cat Skill Manager v1.0
echo ================================================
echo.

echo Checking Python...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH.
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

echo Installing dependencies...
pip install -r requirements.txt --quiet

echo.
echo Starting server...
echo.

python server.py

pause
