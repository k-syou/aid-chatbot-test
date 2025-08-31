#!/usr/bin/env python3
"""
AI 서비스 실행 스크립트
"""

import os
import sys
import asyncio
import logging
from pathlib import Path

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from main import app
import uvicorn
from config import settings

def setup_logging():
    """로깅 설정"""
    # 로그 디렉토리 생성
    log_dir = Path(settings.log_file).parent
    log_dir.mkdir(parents=True, exist_ok=True)
    
    # 로깅 설정
    logging.basicConfig(
        level=getattr(logging, settings.log_level),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(settings.log_file),
            logging.StreamHandler(sys.stdout)
        ]
    )

def check_environment():
    """환경 설정 확인"""
    logger = logging.getLogger(__name__)
    
    # OpenAI API 키 확인
    if settings.openai_api_key == "your_openai_api_key_here":
        logger.warning("⚠️  OpenAI API 키가 설정되지 않았습니다!")
        logger.warning("   env_example.txt를 .env로 복사하고 실제 API 키를 설정하세요.")
        logger.warning("   또는 환경 변수 OPENAI_API_KEY를 설정하세요.")
        return False
    
    # ChromaDB 디렉토리 생성
    chroma_dir = Path(settings.chroma_persist_directory)
    chroma_dir.mkdir(parents=True, exist_ok=True)
    logger.info(f"ChromaDB 디렉토리: {chroma_dir.absolute()}")
    
    return True

def main():
    """메인 실행 함수"""
    print("🚀 AID Chatbot AI Service 시작 중...")
    
    # 로깅 설정
    setup_logging()
    logger = logging.getLogger(__name__)
    
    # 환경 설정 확인
    if not check_environment():
        logger.error("❌ 환경 설정이 올바르지 않습니다.")
        logger.error("   서비스를 시작할 수 없습니다.")
        sys.exit(1)
    
    logger.info("✅ 환경 설정 확인 완료")
    logger.info(f"🌐 서버 주소: http://{settings.host}:{settings.port}")
    logger.info(f"🔧 디버그 모드: {settings.debug}")
    logger.info(f"🤖 LLM 모델: {settings.openai_model}")
    
    # 서버 시작
    try:
        uvicorn.run(
            "main:app",
            host=settings.host,
            port=settings.port,
            reload=settings.debug,
            log_level=settings.log_level.lower()
        )
    except KeyboardInterrupt:
        logger.info("👋 서비스가 중단되었습니다.")
    except Exception as e:
        logger.error(f"❌ 서비스 실행 중 오류 발생: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
