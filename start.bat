@echo off
chcp 65001 >nul 2>&1
title MetaGPT Quick Start

cd /d "%~dp0"
set "PROJECT_DIR=%CD%"
set "VENV_PYTHON=%PROJECT_DIR%\.venv\Scripts\python.exe"
set "BACKEND_DIR=%PROJECT_DIR%\backend"
set "FRONTEND_DIR=%PROJECT_DIR%\frontend"

echo ========================================
echo   MetaGPT Quick Start
echo ========================================
echo.

if not exist "%VENV_PYTHON%" (
    echo ERROR: Virtual environment not found!
    echo Please run: python -m venv .venv
    pause
    exit /b 1
)

echo [1/2] Starting backend...
cd /d "%BACKEND_DIR%"
start "MetaGPT-Backend" cmd /k "title Backend && %VENV_PYTHON% main.py"

timeout /t 3 /nobreak >nul

echo [2/2] Starting frontend...
cd /d "%FRONTEND_DIR%"
start "MetaGPT-Frontend" cmd /k "title Frontend && npm run dev"

timeout /t 2 /nobreak >nul

echo.
echo ========================================
echo   Services Started!
echo ========================================
echo.
echo   Backend:  http://localhost:8000
echo   Frontend: http://localhost:3000
echo   API Docs: http://localhost:8000/docs
echo.
echo   To stop: Close the windows or run stop.bat
echo.
pause
