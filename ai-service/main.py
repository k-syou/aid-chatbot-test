import asyncio
import logging
from datetime import datetime
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import uvicorn

from config import settings, set_environment_variables
from llm.openai_llm import OpenAILLM
from rag.rag_service import RAGService

# 로깅 설정
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 환경 변수 설정
set_environment_variables()

# FastAPI 앱 생성
app = FastAPI(
    title="AID Chatbot AI Service",
    description="사내 문서 기반 AI 챗봇 서비스",
    version="1.0.0"
)

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic 모델
class ChatRequest(BaseModel):
    text: str
    sender: str
    serviceId: str
    timestamp: str
    isMCPEnabled: bool = False

class ChatResponse(BaseModel):
    id: str
    text: str
    sender: str
    serviceId: str
    timestamp: str
    isMCPEnabled: bool = False

class DocumentUploadRequest(BaseModel):
    content: str
    serviceId: str
    source: str = "manual"

class HealthResponse(BaseModel):
    status: str
    llmStatus: str
    ragStatus: str
    timestamp: str

# 전역 서비스 인스턴스
llm_service: Optional[OpenAILLM] = None
rag_service: Optional[RAGService] = None

@app.on_event("startup")
async def startup_event():
    """애플리케이션 시작 시 초기화"""
    global llm_service, rag_service
    
    try:
        logger.info("AI 서비스 시작 중...")
        
        # LLM 서비스 초기화
        llm_service = OpenAILLM()
        
        # LLM 설정 검증
        if not llm_service.validate_config():
            logger.warning("LLM 설정이 유효하지 않습니다. 기본 응답 모드로 실행됩니다.")
            llm_service = None
        
        # RAG 서비스 초기화
        if llm_service:
            rag_service = RAGService(llm_service, {
                "chroma_persist_directory": settings.chroma_persist_directory,
                "chunk_size": settings.chunk_size,
                "chunk_overlap": settings.chunk_overlap,
                "similarity_top_k": settings.similarity_top_k
            })
            logger.info("RAG 서비스 초기화 완료")
        else:
            logger.warning("LLM 서비스가 없어 RAG 서비스를 초기화할 수 없습니다.")
        
        logger.info("AI 서비스 시작 완료")
        
    except Exception as e:
        logger.error(f"서비스 초기화 실패: {str(e)}")
        raise

@app.get("/", response_model=Dict[str, str])
async def root():
    """루트 엔드포인트"""
    return {
        "message": "AID Chatbot AI Service",
        "version": "1.0.0",
        "status": "running"
    }

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """서비스 상태 확인"""
    try:
        llm_status = "healthy" if llm_service and await llm_service.health_check() else "unhealthy"
        rag_status = "healthy" if rag_service else "unhealthy"
        
        return HealthResponse(
            status="healthy" if llm_status == "healthy" else "degraded",
            llmStatus=llm_status,
            ragStatus=rag_status,
            timestamp=datetime.now().isoformat()
        )
    except Exception as e:
        logger.error(f"헬스 체크 실패: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """채팅 메시지 처리"""
    try:
        if not llm_service:
            raise HTTPException(status_code=503, detail="LLM 서비스가 사용할 수 없습니다.")
        
        # RAG를 사용한 응답 생성
        if rag_service:
            response_text = await rag_service.generate_response(
                query=request.text,
                serviceId=request.serviceId,
                use_rag=True
            )
        else:
            # RAG 없이 직접 응답
            from llm.base_llm import ChatMessage
            messages = [ChatMessage(role="user", content=request.text)]
            response = await llm_service.chat_completion(messages)
            response_text = response.content
        
        # 응답 생성
        import uuid
        response = ChatResponse(
            id=str(uuid.uuid4()),
            text=response_text,
            sender="bot",
            serviceId=request.serviceId,
            timestamp=datetime.now().isoformat(),
            isMCPEnabled=request.isMCPEnabled
        )
        
        logger.info(f"채팅 응답 생성 완료: {request.serviceId}")
        return response
        
    except Exception as e:
        logger.error(f"채팅 처리 실패: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/documents/upload")
async def upload_document(request: DocumentUploadRequest):
    """문서 업로드 및 RAG 시스템에 추가"""
    try:
        if not rag_service:
            raise HTTPException(status_code=503, detail="RAG 서비스가 사용할 수 없습니다.")
        
        from langchain.schema import Document
        document = Document(
            page_content=request.content,
            metadata={"source": request.source, "serviceId": request.serviceId}
        )
        
        await rag_service.add_documents([document], request.serviceId)
        
        return {"message": "문서 업로드 완료", "serviceId": request.serviceId}
        
    except Exception as e:
        logger.error(f"문서 업로드 실패: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/documents/info")
async def get_documents_info():
    """문서 컬렉션 정보 조회"""
    try:
        if not rag_service:
            raise HTTPException(status_code=503, detail="RAG 서비스가 사용할 수 없습니다.")
        
        return rag_service.get_collection_info()
        
    except Exception as e:
        logger.error(f"문서 정보 조회 실패: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/documents/clear")
async def clear_documents():
    """문서 컬렉션 초기화"""
    try:
        if not rag_service:
            raise HTTPException(status_code=503, detail="RAG 서비스가 사용할 수 없습니다.")
        
        rag_service.clear_collection()
        return {"message": "문서 컬렉션 초기화 완료"}
        
    except Exception as e:
        logger.error(f"문서 컬렉션 초기화 실패: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )
