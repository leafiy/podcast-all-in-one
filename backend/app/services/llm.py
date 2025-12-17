"""LLM 服务 - 支持多种 LLM 提供商"""
from typing import Optional, Dict, Any
import asyncio
import httpx
from openai import OpenAI
from anthropic import Anthropic
import google.generativeai as genai


class LLMService:
    """统一的 LLM 服务接口"""
    
    def __init__(self, config: Dict[str, Any]):
        self.provider = config.get("provider", "openai")
        self.config = config
        
        # 初始化对应的客户端
        if self.provider == "openai":
            openai_config = config.get("openai", {})
            self.client = OpenAI(
                api_key=openai_config.get("api_key"),
                base_url=openai_config.get("base_url", "https://api.openai.com/v1")
            )
            self.model = openai_config.get("model", "gpt-4")
        elif self.provider == "anthropic":
            anthropic_config = config.get("anthropic", {})
            self.client = Anthropic(api_key=anthropic_config.get("api_key"))
            self.model = anthropic_config.get("model", "claude-3-5-sonnet-20241022")
        elif self.provider == "google":
            google_config = config.get("google", {})
            genai.configure(api_key=google_config.get("api_key"))
            self.client = genai
            self.model = google_config.get("model", "gemini-pro")
        elif self.provider == "ollama":
            ollama_config = config.get("ollama", {})
            self.base_url = ollama_config.get("base_url", "http://localhost:11434")
            self.model = ollama_config.get("model", "llama2")
            self.client = None
        else:
            raise ValueError(f"不支持的 LLM 提供商: {self.provider}")
    
    async def generate(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """生成文本"""
        if self.provider == "openai":
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            # OpenAI SDK 支持异步，但这里使用同步调用（在异步函数中）
            import asyncio
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                lambda: self.client.chat.completions.create(
                    model=self.model,
                    messages=messages
                )
            )
            return response.choices[0].message.content
        
        elif self.provider == "anthropic":
            messages = []
            if system_prompt:
                # Anthropic 使用 system 参数
                response = await asyncio.get_event_loop().run_in_executor(
                    None,
                    lambda: self.client.messages.create(
                        model=self.model,
                        max_tokens=4096,
                        system=system_prompt,
                        messages=[{"role": "user", "content": prompt}]
                    )
                )
            else:
                response = await asyncio.get_event_loop().run_in_executor(
                    None,
                    lambda: self.client.messages.create(
                        model=self.model,
                        max_tokens=4096,
                        messages=[{"role": "user", "content": prompt}]
                    )
                )
            return response.content[0].text
        
        elif self.provider == "google":
            model = self.client.GenerativeModel(self.model)
            full_prompt = prompt
            if system_prompt:
                full_prompt = f"{system_prompt}\n\n{prompt}"
            
            import asyncio
            response = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: model.generate_content(full_prompt)
            )
            return response.text
        
        elif self.provider == "ollama":
            async with httpx.AsyncClient() as client:
                messages = []
                if system_prompt:
                    messages.append({"role": "system", "content": system_prompt})
                messages.append({"role": "user", "content": prompt})
                
                response = await client.post(
                    f"{self.base_url}/api/chat",
                    json={
                        "model": self.model,
                        "messages": messages
                    },
                    timeout=300.0
                )
                response.raise_for_status()
                return response.json()["message"]["content"]
        
        else:
            raise ValueError(f"不支持的提供商: {self.provider}")
