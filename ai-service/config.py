import os
from typing import Optional
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv()

class Settings(BaseSettings):
    # OpenAI 설정
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "your_openai_api_key_here")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
    openai_max_tokens: int = int(os.getenv("OPENAI_MAX_TOKENS", "1000"))
    openai_temperature: float = float(os.getenv("OPENAI_TEMPERATURE", "0.7"))
    
    # 서버 설정
    host: str = os.getenv("HOST", "0.0.0.0")
    port: int = int(os.getenv("PORT", "8000"))
    debug: bool = os.getenv("DEBUG", "true").lower() == "true"
    
    # RAG 설정
    chunk_size: int = int(os.getenv("CHUNK_SIZE", "1000"))
    chunk_overlap: int = int(os.getenv("CHUNK_OVERLAP", "200"))
    similarity_top_k: int = int(os.getenv("SIMILARITY_TOP_K", "5"))
    
    # 벡터 DB 설정 (ChromaDB)
    chroma_persist_directory: str = os.getenv("CHROMA_PERSIST_DIRECTORY", "./chroma_db")
    
    # OpenSearch 설정 (향후 사용)
    opensearch_host: str = os.getenv("OPENSEARCH_HOST", "localhost")
    opensearch_port: int = int(os.getenv("OPENSEARCH_PORT", "9200"))
    opensearch_username: str = os.getenv("OPENSEARCH_USERNAME", "admin")
    opensearch_password: str = os.getenv("OPENSEARCH_PASSWORD", "admin")
    
    # MCP 설정
    mcp_enabled: bool = os.getenv("MCP_ENABLED", "true").lower() == "true"
    mcp_timeout: int = int(os.getenv("MCP_TIMEOUT", "30"))
    
    # 로깅 설정
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    log_file: str = os.getenv("LOG_FILE", "./logs/ai_service.log")
    
    class Config:
        env_file = ".env"
        case_sensitive = False

# 전역 설정 인스턴스
settings = Settings()

# 환경 변수 설정 함수
def set_environment_variables():
    """환경 변수를 설정합니다."""
    os.environ["OPENAI_API_KEY"] = settings.openai_api_key
    os.environ["OPENAI_MODEL"] = settings.openai_model
    os.environ["OPENAI_MAX_TOKENS"] = str(settings.openai_max_tokens)
    os.environ["OPENAI_TEMPERATURE"] = str(settings.openai_temperature)
