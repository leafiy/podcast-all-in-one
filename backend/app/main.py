"""FastAPI 主应用"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import yaml
from pathlib import Path

from .api.routes import router
from .services.llm import LLMService
from .services.podcast import PodcastService
from .models.database import init_database

app = FastAPI(title="Podcast All-in-One API", version="1.0.0")

# 加载配置
def load_config():
    """加载配置文件"""
    config_path = Path(__file__).parent.parent / "config.yaml"
    if not config_path.exists():
        # 尝试加载示例配置
        example_path = Path(__file__).parent.parent.parent / "config.example.yaml"
        if example_path.exists():
            print(f"警告: 未找到 config.yaml，请复制 config.example.yaml 为 config.yaml 并配置")
            config_path = example_path
        else:
            raise FileNotFoundError("未找到配置文件 config.yaml")
    
    with open(config_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    return config


# 初始化配置和服务
config = load_config()

# 初始化数据库
SessionLocal = init_database(config.get("database", {}))

# 初始化 LLM 服务
llm_service = LLMService(config.get("llm", {}))

# 初始化 Podcast 服务
podcast_service = PodcastService(llm_service, config.get("podcast", {}))

# 将服务存储为全局变量（供依赖注入使用）
# 注意：这不是最佳实践，但在这种情况下可以工作
import sys
sys.modules[__name__].podcast_service = podcast_service
sys.modules[__name__].SessionLocal = SessionLocal

# CORS 配置
cors_origins = config.get("server", {}).get("cors_origins", ["http://localhost:5173"])
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(router, prefix="/api", tags=["api"])


@app.on_event("startup")
async def startup_event():
    """启动事件"""
    print("Podcast All-in-One API 启动成功")
    print(f"LLM 提供商: {config.get('llm', {}).get('provider', 'unknown')}")


@app.on_event("shutdown")
async def shutdown_event():
    """关闭事件"""
    print("Podcast All-in-One API 正在关闭")


if __name__ == "__main__":
    import uvicorn
    server_config = config.get("server", {})
    uvicorn.run(
        "app.main:app",
        host=server_config.get("host", "0.0.0.0"),
        port=server_config.get("port", 8000),
        reload=True
    )
