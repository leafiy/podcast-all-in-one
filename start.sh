#!/bin/bash

# Podcast All-in-One 一键启动脚本

set -e

# 获取脚本所在目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "=========================================="
echo "  Podcast All-in-One 启动脚本"
echo "=========================================="
echo ""

# 颜色定义
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# 检查配置文件
if [ ! -f "backend/config.yaml" ]; then
    echo -e "${YELLOW}警告: 未找到 backend/config.yaml${NC}"
    if [ -f "config.example.yaml" ]; then
        echo -e "${YELLOW}正在从 config.example.yaml 创建配置文件...${NC}"
        cp config.example.yaml backend/config.yaml
        echo -e "${YELLOW}请编辑 backend/config.yaml 并填入你的 API Key${NC}"
    else
        echo -e "${RED}错误: 未找到配置文件${NC}"
        exit 1
    fi
fi

# 检查 Python 是否安装
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}错误: 未找到 python3，请先安装 Python 3.8+${NC}"
    exit 1
fi

# 检查 pip 是否安装
if ! command -v pip3 &> /dev/null && ! command -v pip &> /dev/null; then
    echo -e "${RED}错误: 未找到 pip，请先安装 pip${NC}"
    exit 1
fi

# 检查后端依赖
echo "检查后端依赖..."
MISSING_DEPS=0
for module in fastapi uvicorn sqlalchemy pydantic pyyaml; do
    if ! python3 -c "import $module" 2>/dev/null; then
        MISSING_DEPS=1
        break
    fi
done

if [ $MISSING_DEPS -eq 1 ] || [ ! -f "backend/.deps_installed" ]; then
    echo -e "${YELLOW}正在安装后端依赖...${NC}"
    cd backend
    
    # 使用 pip3 或 pip
    if command -v pip3 &> /dev/null; then
        PIP_CMD="pip3"
    else
        PIP_CMD="pip"
    fi
    
    if $PIP_CMD install -r requirements.txt; then
        touch .deps_installed
        echo -e "${GREEN}后端依赖安装成功！${NC}"
    else
        echo -e "${RED}后端依赖安装失败，请检查网络连接和 pip 配置${NC}"
        cd ..
        exit 1
    fi
    cd ..
else
    echo -e "${GREEN}后端依赖已安装${NC}"
fi

# 检查 Node.js 是否安装
if ! command -v node &> /dev/null; then
    echo -e "${RED}错误: 未找到 Node.js，请先安装 Node.js 16+${NC}"
    exit 1
fi

# 检查 npm 是否安装
if ! command -v npm &> /dev/null; then
    echo -e "${RED}错误: 未找到 npm，请先安装 npm${NC}"
    exit 1
fi

# 检查前端依赖
echo "检查前端依赖..."
if [ ! -d "frontend/node_modules" ] || [ ! -f "frontend/.deps_installed" ]; then
    echo -e "${YELLOW}正在安装前端依赖...${NC}"
    cd frontend
    
    if npm install; then
        touch .deps_installed
        echo -e "${GREEN}前端依赖安装成功！${NC}"
    else
        echo -e "${RED}前端依赖安装失败，请检查网络连接和 npm 配置${NC}"
        cd ..
        exit 1
    fi
    cd ..
else
    echo -e "${GREEN}前端依赖已安装${NC}"
fi

# 清理函数
cleanup() {
    echo ""
    echo -e "${YELLOW}正在停止服务...${NC}"
    kill $BACKEND_PID 2>/dev/null || true
    kill $FRONTEND_PID 2>/dev/null || true
    exit 0
}

# 注册清理函数
trap cleanup SIGINT SIGTERM

# 启动后端
echo ""
echo -e "${GREEN}启动后端服务 (端口 8000)...${NC}"
cd backend
python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000 > ../backend.log 2>&1 &
BACKEND_PID=$!
cd ..

# 等待后端启动
sleep 3

# 检查后端是否启动成功
if ! kill -0 $BACKEND_PID 2>/dev/null; then
    echo -e "${RED}后端启动失败，请查看 backend.log${NC}"
    exit 1
fi

# 启动前端
echo -e "${GREEN}启动前端服务 (端口 8080)...${NC}"
cd frontend
npm run dev > ../frontend.log 2>&1 &
FRONTEND_PID=$!
cd ..

# 等待前端启动
sleep 3

# 检查前端是否启动成功
if ! kill -0 $FRONTEND_PID 2>/dev/null; then
    echo -e "${RED}前端启动失败，请查看 frontend.log${NC}"
    kill $BACKEND_PID 2>/dev/null || true
    exit 1
fi

echo ""
echo -e "${GREEN}=========================================="
echo "  服务启动成功！"
echo "==========================================${NC}"
echo ""
echo -e "前端地址: ${GREEN}http://localhost:8080${NC}"
echo -e "后端地址: ${GREEN}http://localhost:8000${NC}"
echo -e "API 文档: ${GREEN}http://localhost:8000/docs${NC}"
echo ""
echo -e "${YELLOW}按 Ctrl+C 停止所有服务${NC}"
echo ""

# 等待用户中断
wait
