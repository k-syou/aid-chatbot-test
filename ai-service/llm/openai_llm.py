import os
import asyncio
from typing import List, Dict, Any
from openai import AsyncOpenAI
from .base_llm import BaseLLM, ChatMessage, ChatResponse
from config import settings
import logging

logger = logging.getLogger(__name__)

class OpenAILLM(BaseLLM):
    """OpenAI API를 사용하는 LLM 구현체"""
    
    def __init__(self, config: Dict[str, Any] = None):
        if config is None:
            config = {
                "api_key": settings.openai_api_key,
                "model": settings.openai_model,
                "max_tokens": settings.openai_max_tokens,
                "temperature": settings.openai_temperature
            }
        
        super().__init__(config)
        
        # OpenAI 클라이언트 초기화
        self.client = AsyncOpenAI(api_key=config["api_key"])
        self.model = config["model"]
        self.max_tokens = config["max_tokens"]
        self.temperature = config["temperature"]
        
        logger.info(f"OpenAI LLM 초기화 완료: {self.model}")
    
    async def chat_completion(
        self, 
        messages: List[ChatMessage], 
        **kwargs
    ) -> ChatResponse:
        """OpenAI Chat Completion API 호출"""
        try:
            # 메시지 형식 변환
            formatted_messages = self.format_messages(messages)
            
            # API 호출
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=formatted_messages,
                max_tokens=kwargs.get("max_tokens", self.max_tokens),
                temperature=kwargs.get("temperature", self.temperature),
                stream=False
            )
            
            # 응답 파싱
            content = response.choices[0].message.content
            usage = {
                "prompt_tokens": response.usage.prompt_tokens,
                "completion_tokens": response.usage.completion_tokens,
                "total_tokens": response.usage.total_tokens
            } if response.usage else None
            
            return ChatResponse(
                content=content,
                model=self.model,
                usage=usage,
                metadata={"openai_response_id": response.id}
            )
            
        except Exception as e:
            logger.error(f"OpenAI API 호출 실패: {str(e)}")
            raise
    
    async def generate_embedding(self, text: str) -> List[float]:
        """OpenAI Embedding API 호출"""
        try:
            response = await self.client.embeddings.create(
                model="text-embedding-ada-002",
                input=text
            )
            
            return response.data[0].embedding
            
        except Exception as e:
            logger.error(f"OpenAI Embedding API 호출 실패: {str(e)}")
            raise
    
    async def health_check(self) -> bool:
        """OpenAI API 상태 확인"""
        try:
            # 간단한 API 호출로 상태 확인
            response = await self.client.models.list()
            return len(response.data) > 0
        except Exception as e:
            logger.error(f"OpenAI API 상태 확인 실패: {str(e)}")
            return False
    
    def get_required_config_fields(self) -> List[str]:
        """OpenAI에 필요한 설정 필드"""
        return ["api_key", "model"]
    
    def validate_config(self) -> bool:
        """OpenAI 설정 유효성 검사"""
        if not super().validate_config():
            return False
        
        # API 키가 기본값이 아닌지 확인
        if self.config["api_key"] == "your_openai_api_key_here":
            logger.warning("OpenAI API 키가 설정되지 않았습니다.")
            return False
        
        return True
