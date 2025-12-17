"""Database models and setup"""
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os
from pathlib import Path

Base = declarative_base()


class Podcast(Base):
    """Podcast 数据模型"""
    __tablename__ = "podcasts"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    script = Column(Text, nullable=True)
    summary = Column(Text, nullable=True)
    cover_image_path = Column(String, nullable=True)
    audio_file_path = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


def get_database_url(config: dict) -> str:
    """根据配置获取数据库 URL"""
    db_type = config.get("type", "sqlite")
    
    if db_type == "sqlite":
        db_path = config.get("sqlite", {}).get("path", "podcast.db")
        # 确保目录存在
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        return f"sqlite:///{db_path}"
    elif db_type == "postgresql":
        pg_config = config.get("postgresql", {})
        return (
            f"postgresql://{pg_config.get('user')}:{pg_config.get('password')}"
            f"@{pg_config.get('host')}:{pg_config.get('port')}/{pg_config.get('database')}"
        )
    else:
        raise ValueError(f"不支持的数据库类型: {db_type}")


def init_database(config: dict):
    """初始化数据库"""
    database_url = get_database_url(config)
    engine = create_engine(database_url, connect_args={"check_same_thread": False} if "sqlite" in database_url else {})
    
    # 创建所有表
    Base.metadata.create_all(bind=engine)
    
    # 创建会话工厂
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return SessionLocal


def get_db_session(SessionLocal):
    """获取数据库会话"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
