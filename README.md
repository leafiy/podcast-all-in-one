# Podcast All-in-One

一个简洁、开源的 Podcast 生成工具，使用大语言模型自动生成 Podcast 脚本。

## 特性

- 🎯 **前后端分离**：现代化的架构设计
- 🎨 **美观的 UI**：使用 Vue 3 + shadcn-vue 构建
- 🤖 **多 LLM 支持**：支持 OpenAI、Anthropic、Google Gemini、Ollama
- ⚙️ **配置化**：所有配置集中在 `config.yaml` 文件中
- 📝 **简化流程**：专注于核心功能，无需复杂的 prompt 配置

## 项目结构

```
podcast-all-in-one/
├── backend/              # 后端代码（FastAPI）
│   ├── app/
│   │   ├── api/         # API 路由
│   │   ├── models/      # 数据模型
│   │   ├── services/    # 业务逻辑
│   │   └── main.py      # 应用入口
│   ├── config.yaml      # 配置文件（需要创建）
│   └── requirements.txt # Python 依赖
├── frontend/             # 前端代码（Vue 3）
│   ├── src/
│   │   ├── components/  # UI 组件
│   │   ├── views/       # 页面视图
│   │   └── lib/         # 工具函数
│   └── package.json
├── config.example.yaml  # 配置示例文件
└── README.md
```

## 快速开始

### 1. 配置

复制配置示例文件并填入你的配置：

```bash
cp config.example.yaml backend/config.yaml
```

编辑 `backend/config.yaml`，填入你的 API Key 和配置：

```yaml
llm:
  provider: "openai"  # 或 anthropic, google, ollama
  openai:
    api_key: "your-api-key"
    model: "gpt-4"
```

### 2. 安装后端依赖

```bash
cd backend
pip install -r requirements.txt
```

### 3. 启动后端服务

```bash
cd backend
python -m app.main
```

或者使用 uvicorn：

```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. 安装前端依赖

```bash
cd frontend
npm install
```

### 5. 启动前端开发服务器

```bash
cd frontend
npm run dev
```

访问 http://localhost:8080 查看应用。

### 一键启动（推荐）

使用一键启动脚本同时启动前端和后端：

**Linux/macOS:**
```bash
./start.sh
```

**Windows:**
```bash
start.bat
```

脚本会自动：
- **环境检查**：检查 Python、Node.js、pip、npm 是否已安装
- **自动安装依赖**：
  - 检查并安装后端 Python 依赖（如果缺失）
  - 检查并安装前端 Node.js 依赖（如果缺失）
- **创建配置文件**：如果不存在则从 `config.example.yaml` 创建
- **启动服务**：
  - 启动后端服务（端口 8000）
  - 启动前端服务（端口 8080）

**首次运行会自动安装所有依赖，可能需要几分钟时间。**

## 配置说明

### LLM 配置

支持以下 LLM 提供商：

- **OpenAI**: 需要 `api_key` 和 `model`
- **Anthropic**: 需要 `api_key` 和 `model`
- **Google Gemini**: 需要 `api_key` 和 `model`
- **Ollama**: 需要 `base_url` 和 `model`（本地运行）

### 数据库配置

默认使用 SQLite，也可以配置 PostgreSQL：

```yaml
database:
  type: "sqlite"
  sqlite:
    path: "podcast.db"
```

### 服务器配置

```yaml
server:
  host: "0.0.0.0"
  port: 8000
  cors_origins:
    - "http://localhost:8080"
```

## API 文档

启动后端服务后，访问 http://localhost:8000/docs 查看自动生成的 API 文档。

### 主要 API 端点

- `GET /api/podcasts` - 获取所有 Podcast
- `POST /api/podcasts` - 创建新 Podcast
- `GET /api/podcasts/{id}` - 获取单个 Podcast
- `POST /api/podcasts/{id}/generate-script` - 生成脚本
- `POST /api/podcasts/{id}/generate-summary` - 生成摘要
- `POST /api/podcasts/{id}/generate-title` - 生成标题

## 使用流程

1. **创建 Podcast**：输入标题和内容
2. **生成脚本**：点击"生成脚本"按钮，系统会使用 LLM 将内容改写为对话形式的 Podcast 脚本
3. **生成摘要**：自动生成 Podcast 摘要
4. **生成标题**：如果标题为空，可以自动生成

生成的脚本格式：

```
[S1] Welcome to today's podcast. Let's dive into this fascinating story.
[S2] I'm really excited to share this with our listeners.
[S1] So, the story begins with...
```

## 开发

### 后端开发

```bash
cd backend
# 安装依赖
pip install -r requirements.txt

# 运行开发服务器（自动重载）
uvicorn app.main:app --reload
```

### 前端开发

```bash
cd frontend
# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

## 技术栈

### 后端
- FastAPI - 现代 Python Web 框架
- SQLAlchemy - ORM
- Pydantic - 数据验证

### 前端
- Vue 3 - 渐进式 JavaScript 框架
- TypeScript - 类型安全
- Tailwind CSS - 实用优先的 CSS 框架
- Radix Vue - 无样式 UI 组件
- Vite - 快速的前端构建工具

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！
