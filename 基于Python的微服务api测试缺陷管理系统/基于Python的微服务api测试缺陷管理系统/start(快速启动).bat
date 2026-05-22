@echo off
chcp 65001 >nul 2>&1
title API Test Defect Management System
echo.
echo ========================================
echo   Starting API Test Defect System
echo ========================================
echo.

:: Start backend
echo [Backend] Starting...
start "API Backend" cmd /c "cd /d %~dp0project\backend && python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000"

:: Wait 2 seconds
timeout /t 2 /nobreak >nul

:: Start frontend
echo [Frontend] Starting...
start "API Frontend" cmd /c "cd /d %~dp0project\frontend && npm run dev"

echo.
echo ========================================
echo   Services starting, please wait...
echo.
echo   Frontend: http://localhost:5173
echo   Backend: http://localhost:8000
echo   API Docs: http://localhost:8000/docs
echo.
echo   Closing this window will NOT stop services
echo ========================================
echo.
pause