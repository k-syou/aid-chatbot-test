import os
import asyncio
from typing import List, Dict, Any, Optional
from pathlib import Path
import chromadb
from chromadb.config import Settings as ChromaSettings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document
from llm.base_llm import BaseLLM, ChatMessage
import logging

logger = logging.getLogger(__name__)

class RAGService:
    """RAG (Retrieval Augmented Generation) 서비스"""
    
    def __init__(self, llm: BaseLLM, config: Dict[str, Any] = None):
        self.llm = llm
        self.config = config or {}
        
        # ChromaDB 초기화
        self.chroma_client = chromadb.PersistentClient(
            path=config.get("chroma_persist_directory", "./chroma_db")
        )
        
        # 컬렉션 이름
        self.collection_name = "company_documents"
        
        # 텍스트 분할기
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=config.get("chunk_size", 1000),
            chunk_overlap=config.get("chunk_overlap", 200),
            length_function=len,
        )
        
        # 컬렉션 가져오기 또는 생성
        self.collection = self._get_or_create_collection()
        
        logger.info("RAG 서비스 초기화 완료")
    
    def _get_or_create_collection(self):
        """ChromaDB 컬렉션 가져오기 또는 생성"""
        try:
            # 기존 컬렉션이 있는지 확인
            collections = self.chroma_client.list_collections()
            collection_names = [col.name for col in collections]
            
            if self.collection_name in collection_names:
                logger.info(f"기존 컬렉션 사용: {self.collection_name}")
                return self.chroma_client.get_collection(self.collection_name)
            else:
                logger.info(f"새 컬렉션 생성: {self.collection_name}")
                return self.chroma_client.create_collection(
                    name=self.collection_name,
                    metadata={"description": "사내 문서 임베딩 저장소"}
                )
        except Exception as e:
            logger.error(f"컬렉션 생성/가져오기 실패: {str(e)}")
            raise
    
    async def add_documents(self, documents: List[Document], serviceId: str = "general"):
        """문서를 RAG 시스템에 추가"""
        try:
            # 문서 분할
            chunks = self.text_splitter.split_documents(documents)
            
            # 임베딩 생성 및 저장
            for i, chunk in enumerate(chunks):
                # 임베딩 생성
                embedding = await self.llm.generate_embedding(chunk.page_content)
                
                # 메타데이터 준비
                metadata = {
                    "serviceId": serviceId,
                    "source": chunk.metadata.get("source", "unknown"),
                    "chunk_index": i,
                    "total_chunks": len(chunks)
                }
                
                # ChromaDB에 저장
                self.collection.add(
                    embeddings=[embedding],
                    documents=[chunk.page_content],
                    metadatas=[metadata],
                    ids=[f"{serviceId}_{i}_{hash(chunk.page_content)}"]
                )
            
            logger.info(f"{len(chunks)}개 청크를 {serviceId} 서비스에 추가 완료")
            
        except Exception as e:
            logger.error(f"문서 추가 실패: {str(e)}")
            raise
    
    async def query(self, query_text: str, serviceId: str = "general", top_k: int = 5) -> List[Dict[str, Any]]:
        """쿼리 기반 관련 문서 검색"""
        try:
            # 쿼리 임베딩 생성
            query_embedding = await self.llm.generate_embedding(query_text)
            
            # 유사도 검색
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                where={"serviceId": serviceId}
            )
            
            # 결과 정리
            documents = []
            for i in range(len(results["documents"][0])):
                doc = {
                    "content": results["documents"][0][i],
                    "metadata": results["metadatas"][0][i],
                    "distance": results["distances"][0][i] if "distances" in results else None
                }
                documents.append(doc)
            
            logger.info(f"'{query_text}' 쿼리에 대해 {len(documents)}개 문서 검색 완료")
            return documents
            
        except Exception as e:
            logger.error(f"쿼리 검색 실패: {str(e)}")
            raise
    
    async def generate_response(
        self, 
        query: str, 
        serviceId: str = "general",
        use_rag: bool = True
    ) -> str:
        """RAG를 사용하여 응답 생성"""
        try:
            if use_rag:
                # 관련 문서 검색
                relevant_docs = await self.query(query, serviceId)
                
                if relevant_docs:
                    # 컨텍스트 구성
                    context = "\n\n".join([doc["content"] for doc in relevant_docs])
                    
                    # RAG 프롬프트 구성
                    system_prompt = f"""당신은 사내 문서를 기반으로 질문에 답변하는 AI 어시스턴트입니다.
                    
사용 가능한 문서 정보:
{context}

위 문서 정보를 바탕으로 사용자의 질문에 정확하고 도움이 되는 답변을 제공하세요.
만약 문서에 관련 정보가 없다면, 그 사실을 명시하고 일반적인 조언을 제공하세요.

사용자 질문: {query}"""
                    
                    messages = [
                        ChatMessage(role="system", content=system_prompt),
                        ChatMessage(role="user", content=query)
                    ]
                    
                    # LLM 응답 생성
                    response = await self.llm.chat_completion(messages)
                    return response.content
                else:
                    # 관련 문서가 없는 경우 LLM에 직접 요청
                    logger.info("관련 문서가 없어 LLM에 직접 요청합니다.")
                    messages = [ChatMessage(role="user", content=query)]
                    response = await self.llm.chat_completion(messages)
                    return response.content
            else:
                # RAG 없이 직접 응답
                messages = [ChatMessage(role="user", content=query)]
                response = await self.llm.chat_completion(messages)
                return response.content
                
        except Exception as e:
            logger.error(f"응답 생성 실패: {str(e)}")
            return f"죄송합니다. 응답 생성 중 오류가 발생했습니다: {str(e)}"
    
    def get_collection_info(self) -> Dict[str, Any]:
        """컬렉션 정보 조회"""
        try:
            count = self.collection.count()
            return {
                "collection_name": self.collection_name,
                "document_count": count,
                "serviceIds": list(set([
                    doc["serviceId"] for doc in self.collection.get()["metadatas"]
                ])) if count > 0 else []
            }
        except Exception as e:
            logger.error(f"컬렉션 정보 조회 실패: {str(e)}")
            return {"error": str(e)}
    
    def clear_collection(self):
        """컬렉션 초기화"""
        try:
            self.chroma_client.delete_collection(self.collection_name)
            self.collection = self._get_or_create_collection()
            logger.info("컬렉션 초기화 완료")
        except Exception as e:
            logger.error(f"컬렉션 초기화 실패: {str(e)}")
            raise
