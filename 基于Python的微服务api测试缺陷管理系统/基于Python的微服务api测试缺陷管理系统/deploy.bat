@echo off
chcp 65001 >nul
echo ========================================
echo   API测试缺陷管理系统 - 一键部署
echo ========================================
echo.

:: 检查 Python
echo [1/4] 检查 Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo   [错误] 请先安装 Python 3.11+
    echo   下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)
echo   OK

:: 检查 Node.js
echo.
echo [2/4] 检查 Node.js...
node --version >nul 2>&1
if errorlevel 1 (
    echo   [错误] 请先安装 Node.js
    echo   下载地址: https://nodejs.org/
    pause
    exit /b 1
)
echo   OK

:: 安装后端依赖
echo.
echo [3/4] 安装后端依赖...
cd /d "%~dp0project\backend"
python -m pip install -r requirements.txt --quiet
if errorlevel 1 (
    echo   [错误] 后端依赖安装失败
    pause
    exit /b 1
)
echo   OK

:: 安装前端依赖
echo.
echo [4/4] 安装前端依赖...
cd /d "%~dp0project\frontend"
call npm install --silent
if errorlevel 1 (
    echo   [错误] 前端依赖安装失败
    pause
    exit /b 1
)
echo   OK

:: 构建前端
echo.
echo [5/5] 构建前端...
call npm run build --silent
if errorlevel 1 (
    echo   [错误] 前端构建失败
    pause
    exit /b 1
)
echo   OK

echo.
echo ========================================
echo   部署完成！
echo ========================================
echo.
echo   启动命令:
echo   后端: cd project\backend ^&^& python -m uvicorn app.main:app --reload --port 8000
echo   前端: cd project\frontend ^&^& npm run dev
echo.
echo   或双击运行 start.bat 启动所有服务
echo.
pause