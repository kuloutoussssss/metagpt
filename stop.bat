@echo off
chcp 65001 >nul 2>&1
title MetaGPT Stop

echo ========================================
echo   MetaGPT Stop Services
echo ========================================
echo.

echo [Stopping backend on port 8000...]
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8000.*LISTENING" 2^>nul') do (
    taskkill /F /PID %%a >nul 2>&1
)

echo [Stopping frontend on port 3000...]
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":3000.*LISTENING" 2^>nul') do (
    taskkill /F /PID %%a >nul 2>&1
)

echo.
echo Done! All services stopped.
echo.
pause
