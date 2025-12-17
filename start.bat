@echo off
REM Podcast All-in-One 一键启动脚本 (Windows)

setlocal enabledelayedexpansion

echo ==========================================
echo   Podcast All-in-One 启动脚本
echo ==========================================
echo.

cd /d "%~dp0"

REM 检查配置文件
if not exist "backend\config.yaml" (
    echo 警告: 未找到 backend\config.yaml
    if exist "config.example.yaml" (
        echo 正在从 config.example.yaml 创建配置文件...
        copy config.example.yaml backend\config.yaml >nul
        echo 请编辑 backend\config.yaml 并填入你的 API Key
    ) else (
        echo 错误: 未找到配置文件
        pause
        exit /b 1
    )
)

REM 检查 Python 是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误: 未找到 Python，请先安装 Python 3.8+
    pause
    exit /b 1
)

REM 检查 pip 是否安装
pip --version >nul 2>&1
if errorlevel 1 (
    echo 错误: 未找到 pip，请先安装 pip
    pause
    exit /b 1
)

REM 检查后端依赖
echo 检查后端依赖...
python -c "import fastapi, uvicorn, sqlalchemy, pydantic, yaml" >nul 2>&1
if errorlevel 1 (
    echo 正在安装后端依赖...
    cd backend
    pip install -r requirements.txt
    if errorlevel 1 (
        echo 后端依赖安装失败，请检查网络连接和 pip 配置
        cd ..
        pause
        exit /b 1
    )
    echo. > .deps_installed
    echo 后端依赖安装成功！
    cd ..
) else (
    if not exist "backend\.deps_installed" (
        echo 正在更新后端依赖...
        cd backend
        pip install -r requirements.txt
        echo. > .deps_installed
        cd ..
    ) else (
        echo 后端依赖已安装
    )
)

REM 检查 Node.js 是否安装
node --version >nul 2>&1
if errorlevel 1 (
    echo 错误: 未找到 Node.js，请先安装 Node.js 16+
    pause
    exit /b 1
)

REM 检查 npm 是否安装
npm --version >nul 2>&1
if errorlevel 1 (
    echo 错误: 未找到 npm，请先安装 npm
    pause
    exit /b 1
)

REM 检查前端依赖
echo 检查前端依赖...
if not exist "frontend\node_modules" (
    echo 正在安装前端依赖...
    cd frontend
    call npm install
    if errorlevel 1 (
        echo 前端依赖安装失败，请检查网络连接和 npm 配置
        cd ..
        pause
        exit /b 1
    )
    echo. > .deps_installed
    echo 前端依赖安装成功！
    cd ..
) else (
    if not exist "frontend\.deps_installed" (
        echo 正在更新前端依赖...
        cd frontend
        call npm install
        echo. > .deps_installed
        cd ..
    ) else (
        echo 前端依赖已安装
    )
)

echo.
echo 启动后端服务 (端口 8000)...
cd backend
start "Podcast Backend" cmd /c "python -m uvicorn app.main:app --host 0.0.0.0 --port 8000"
cd ..

timeout /t 3 /nobreak >nul

echo 启动前端服务 (端口 8080)...
cd frontend
start "Podcast Frontend" cmd /c "npm run dev"
cd ..

timeout /t 3 /nobreak >nul

echo.
echo ==========================================
echo   服务启动成功！
echo ==========================================
echo.
echo 前端地址: http://localhost:8080
echo 后端地址: http://localhost:8000
echo API 文档: http://localhost:8000/docs
echo.
echo 按任意键关闭此窗口（服务将继续运行）
pause >nul
