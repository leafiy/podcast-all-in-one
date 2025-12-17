"""Podcast 生成服务"""
from typing import Dict, Any, Optional
from pathlib import Path
from .llm import LLMService


class PodcastService:
    """Podcast 生成服务"""
    
    def __init__(self, llm_service: LLMService, config: Dict[str, Any]):
        self.llm_service = llm_service
        self.config = config
    
    async def generate_script(self, title: str, content: str) -> str:
        """根据标题和内容生成 Podcast 脚本"""
        system_prompt = """你是一个专业的 Podcast 脚本编写者。你的任务是将给定的故事内容改写成一个适合播客的对话脚本。

要求：
1. 脚本应该是对话形式，包含两个说话人（Speaker 1 和 Speaker 2）
2. 对话要自然流畅，适合口语表达
3. 保持原故事的核心内容和情节
4. 使用 [S1] 和 [S2] 标记来区分两个说话人
5. 每个说话人的话应该简短，适合播客节奏
6. 脚本应该是英文的

格式示例：
[S1] Welcome to today's podcast. Let's dive into this fascinating story.
[S2] I'm really excited to share this with our listeners.
[S1] So, the story begins with...
"""
        
        user_prompt = f"""请将以下故事改写为 Podcast 脚本：

标题：{title}

内容：
{content}

请生成一个完整的 Podcast 脚本，使用 [S1] 和 [S2] 标记来区分两个说话人。"""
        
        script = await self.llm_service.generate(user_prompt, system_prompt)
        return script
    
    async def generate_summary(self, content: str) -> str:
        """生成内容摘要"""
        system_prompt = "你是一个专业的摘要生成器。请为给定的内容生成一个简洁的英文摘要，长度在 100-200 字之间。"
        
        user_prompt = f"请为以下内容生成摘要：\n\n{content}"
        
        summary = await self.llm_service.generate(user_prompt, system_prompt)
        return summary
    
    async def generate_title(self, content: str) -> str:
        """根据内容生成标题"""
        system_prompt = "你是一个专业的标题生成器。请为给定的内容生成一个吸引人的英文标题，长度在 10-15 个单词之间。"
        
        user_prompt = f"请为以下内容生成标题：\n\n{content[:500]}"
        
        title = await self.llm_service.generate(user_prompt, system_prompt)
        # 清理标题，移除引号等
        title = title.strip().strip('"').strip("'")
        return title
