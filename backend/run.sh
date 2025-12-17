#!/bin/bash
# 启动后端服务

cd "$(dirname "$0")"

# 检查配置文件
if [ ! -f "config.yaml" ]; then
    echo "错误: 未找到 config.yaml 配置文件"
    echo "请复制 config.example.yaml 为 config.yaml 并填入配置"
    exit 1
fi

# 检查 Python 依赖
if ! python3 -c "import fastapi" 2>/dev/null; then
    echo "正在安装 Python 依赖..."
    pip install -r requirements.txt
fi

# 启动服务
echo "启动后端服务..."
python3 -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
