from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from pydantic import BaseModel

class ChatMessage(BaseModel):
    """채팅 메시지 모델"""
    role: str  # "user", "assistant", "system"
    content: str
    timestamp: Optional[str] = None

class ChatResponse(BaseModel):
    """채팅 응답 모델"""
    content: str
    model: str
    usage: Optional[Dict[str, Any]] = None
    metadata: Optional[Dict[str, Any]] = None

class BaseLLM(ABC):
    """LLM 추상화 기본 클래스"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.model_name = config.get("model_name", "unknown")
    
    @abstractmethod
    async def chat_completion(
        self, 
        messages: List[ChatMessage], 
        **kwargs
    ) -> ChatResponse:
        """채팅 완성 API 호출"""
        pass
    
    @abstractmethod
    async def generate_embedding(self, text: str) -> List[float]:
        """텍스트 임베딩 생성"""
        pass
    
    @abstractmethod
    async def health_check(self) -> bool:
        """LLM 서비스 상태 확인"""
        pass
    
    def format_messages(self, messages: List[ChatMessage]) -> List[Dict[str, str]]:
        """메시지를 LLM API 형식으로 변환"""
        return [{"role": msg.role, "content": msg.content} for msg in messages]
    
    def validate_config(self) -> bool:
        """설정 유효성 검사"""
        required_fields = self.get_required_config_fields()
        for field in required_fields:
            if field not in self.config or not self.config[field]:
                return False
        return True
    
    @abstractmethod
    def get_required_config_fields(self) -> List[str]:
        """필요한 설정 필드 반환"""
        pass
