# 快速开始指南

## 1. 配置

首先，复制配置示例文件：

```bash
cp config.example.yaml backend/config.yaml
```

然后编辑 `backend/config.yaml`，填入你的 API Key。例如使用 OpenAI：

```yaml
llm:
  provider: "openai"
  openai:
    api_key: "sk-your-api-key-here"
    model: "gpt-4"
```

## 2. 安装和启动（手动方式）

如果你不想使用一键启动脚本，可以手动安装和启动：

### 后端

```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

后端将在 http://localhost:8000 启动。

### 前端

```bash
cd frontend
npm install
npm run dev
```

前端将在 http://localhost:8080 启动。

**注意**：推荐使用下面的一键启动方式，会自动处理依赖安装。

## 一键启动（推荐）

使用一键启动脚本，**会自动检查并安装所有依赖**：

**Linux/macOS:**
```bash
chmod +x start.sh  # 首次使用需要添加执行权限
./start.sh
```

**Windows:**
```bash
start.bat
```

启动脚本会自动完成：
1. **环境检查**：检查 Python、Node.js、pip、npm 是否已安装
2. **自动安装依赖**：
   - 检查后端 Python 依赖，缺失则自动安装
   - 检查前端 Node.js 依赖，缺失则自动安装
3. **创建配置文件**：如果不存在则从 `config.example.yaml` 创建
4. **启动服务**：
   - 后端服务（端口 8000）
   - 前端服务（端口 8080）

**首次运行会自动安装所有依赖，可能需要几分钟时间。**

## 4. 使用

1. 打开浏览器访问 http://localhost:8080
2. 输入标题和内容，点击"创建 Podcast"
3. 点击"生成脚本"按钮，系统会使用 LLM 生成 Podcast 脚本
4. 可以继续生成摘要和标题

## 支持的 LLM 提供商

- **OpenAI**: 需要 API Key
- **Anthropic (Claude)**: 需要 API Key
- **Google Gemini**: 需要 API Key
- **Ollama**: 本地运行，无需 API Key

## 故障排除

### 后端启动失败

- 检查 `backend/config.yaml` 是否存在
- 检查 API Key 是否正确
- 检查 Python 依赖是否安装完整

### 前端无法连接后端

- 检查后端是否在运行（http://localhost:8000）
- 检查前端是否在运行（http://localhost:8080）
- 检查 `vite.config.ts` 中的代理配置
- 检查 CORS 配置是否正确（确保包含 http://localhost:8080）

### LLM 调用失败

- 检查 API Key 是否正确
- 检查网络连接
- 检查模型名称是否正确
