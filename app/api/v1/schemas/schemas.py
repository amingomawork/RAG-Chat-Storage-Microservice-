from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime

# Session Schemas
class ChatSessionCreate(BaseModel):
    user_id: str
    title: str
    is_favorite: bool = False

class ChatSessionUpdate(BaseModel):
    title: Optional[str] = None
    is_favorite: Optional[bool] = None

class ChatSessionResponse(BaseModel):
    id: int
    user_id: str
    title: str
    is_favorite: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    model_config = {"from_attributes": True}

# Message Schemas
class ChatMessageCreate(BaseModel):
    session_id: int
    sender: str
    content: str
    retrieved_context: Optional[Dict[str, Any]] = None

class ChatMessageResponse(BaseModel):
    id: int
    session_id: int
    sender: str
    content: str
    retrieved_context: Optional[Dict[str, Any]] = None
    created_at: datetime
    
    model_config = {"from_attributes": True}

# RAG Schemas
class RAGMessageRequest(BaseModel):
    content: str
    use_rag: bool = True

class RAGMessageResponse(BaseModel):
    user_message: ChatMessageResponse
    assistant_message: ChatMessageResponse
    retrieved_context: Optional[Dict[str, Any]] = None

# Document Schemas
class DocumentCreate(BaseModel):
    content: str
    title: str
    metadata: Optional[Dict[str, Any]] = None

# Pagination Schemas
class PaginationParams(BaseModel):
    page: int = 1
    size: int = 20

class PaginatedResponse(BaseModel):
    items: List[ChatMessageResponse]
    total: int
    page: int
    size: int
    total_pages: int

# Health Check Schema
class HealthResponse(BaseModel):
    status: str
    timestamp: datetime
    version: str = "1.0.0"