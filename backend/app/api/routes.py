"""API 路由"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from ..models.database import Podcast
from ..services.podcast import PodcastService
from ..services.llm import LLMService

router = APIRouter()


# Pydantic 模型
class PodcastCreate(BaseModel):
    title: str
    content: str


class PodcastUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    script: Optional[str] = None
    summary: Optional[str] = None


class PodcastResponse(BaseModel):
    id: int
    title: str
    content: str
    script: Optional[str] = None
    summary: Optional[str] = None
    cover_image_path: Optional[str] = None
    audio_file_path: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class GenerateScriptRequest(BaseModel):
    title: str
    content: str


class GenerateScriptResponse(BaseModel):
    script: str
    success: bool


# 依赖注入
def get_podcast_service() -> PodcastService:
    """获取 Podcast 服务实例"""
    from ..main import podcast_service
    return podcast_service


def get_db():
    """获取数据库会话"""
    from ..main import SessionLocal
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# 路由
@router.get("/")
async def root():
    """根路径"""
    return {"message": "Podcast All-in-One API", "version": "1.0.0"}


@router.get("/health")
async def health():
    """健康检查"""
    return {"status": "ok"}


@router.post("/podcasts", response_model=PodcastResponse)
async def create_podcast(
    podcast: PodcastCreate,
    db: Session = Depends(get_db),
    podcast_service: PodcastService = Depends(get_podcast_service)
):
    """创建新的 Podcast"""
    db_podcast = Podcast(
        title=podcast.title,
        content=podcast.content
    )
    db.add(db_podcast)
    db.commit()
    db.refresh(db_podcast)
    return db_podcast


@router.get("/podcasts", response_model=List[PodcastResponse])
async def list_podcasts(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """获取 Podcast 列表"""
    podcasts = db.query(Podcast).offset(skip).limit(limit).all()
    return podcasts


@router.get("/podcasts/{podcast_id}", response_model=PodcastResponse)
async def get_podcast(
    podcast_id: int,
    db: Session = Depends(get_db)
):
    """获取单个 Podcast"""
    podcast = db.query(Podcast).filter(Podcast.id == podcast_id).first()
    if not podcast:
        raise HTTPException(status_code=404, detail="Podcast not found")
    return podcast


@router.put("/podcasts/{podcast_id}", response_model=PodcastResponse)
async def update_podcast(
    podcast_id: int,
    podcast_update: PodcastUpdate,
    db: Session = Depends(get_db)
):
    """更新 Podcast"""
    podcast = db.query(Podcast).filter(Podcast.id == podcast_id).first()
    if not podcast:
        raise HTTPException(status_code=404, detail="Podcast not found")
    
    for key, value in podcast_update.dict(exclude_unset=True).items():
        setattr(podcast, key, value)
    
    podcast.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(podcast)
    return podcast


@router.delete("/podcasts/{podcast_id}")
async def delete_podcast(
    podcast_id: int,
    db: Session = Depends(get_db)
):
    """删除 Podcast"""
    podcast = db.query(Podcast).filter(Podcast.id == podcast_id).first()
    if not podcast:
        raise HTTPException(status_code=404, detail="Podcast not found")
    
    db.delete(podcast)
    db.commit()
    return {"message": "Podcast deleted successfully"}


@router.post("/podcasts/{podcast_id}/generate-script", response_model=GenerateScriptResponse)
async def generate_script(
    podcast_id: int,
    db: Session = Depends(get_db),
    podcast_service: PodcastService = Depends(get_podcast_service)
):
    """为 Podcast 生成脚本"""
    podcast = db.query(Podcast).filter(Podcast.id == podcast_id).first()
    if not podcast:
        raise HTTPException(status_code=404, detail="Podcast not found")
    
    try:
        script = await podcast_service.generate_script(podcast.title, podcast.content)
        podcast.script = script
        podcast.updated_at = datetime.utcnow()
        db.commit()
        return GenerateScriptResponse(script=script, success=True)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"生成脚本失败: {str(e)}")


@router.post("/podcasts/{podcast_id}/generate-summary")
async def generate_summary(
    podcast_id: int,
    db: Session = Depends(get_db),
    podcast_service: PodcastService = Depends(get_podcast_service)
):
    """为 Podcast 生成摘要"""
    podcast = db.query(Podcast).filter(Podcast.id == podcast_id).first()
    if not podcast:
        raise HTTPException(status_code=404, detail="Podcast not found")
    
    try:
        summary = await podcast_service.generate_summary(podcast.content)
        podcast.summary = summary
        podcast.updated_at = datetime.utcnow()
        db.commit()
        return {"summary": summary, "success": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"生成摘要失败: {str(e)}")


@router.post("/podcasts/{podcast_id}/generate-title")
async def generate_title(
    podcast_id: int,
    db: Session = Depends(get_db),
    podcast_service: PodcastService = Depends(get_podcast_service)
):
    """为 Podcast 生成标题"""
    podcast = db.query(Podcast).filter(Podcast.id == podcast_id).first()
    if not podcast:
        raise HTTPException(status_code=404, detail="Podcast not found")
    
    try:
        title = await podcast_service.generate_title(podcast.content)
        podcast.title = title
        podcast.updated_at = datetime.utcnow()
        db.commit()
        return {"title": title, "success": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"生成标题失败: {str(e)}")
