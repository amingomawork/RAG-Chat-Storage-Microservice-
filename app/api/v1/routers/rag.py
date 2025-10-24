from fastapi import APIRouter, Depends, HTTPException, status, Query, Request
from typing import List
import logging
from app.core.auth.auth import verify_api_key
from app.api.v1.schemas.schemas import DocumentCreate
from app.core.middleware.rate_limiter import rate_limit
from app.rag_service import rag_service

# Setup logger
logger = logging.getLogger(__name__)

router = APIRouter(tags=["rag"])

@router.post("/documents")
@rate_limit()
async def add_documents(
    request: Request,
    documents: List[DocumentCreate],
    api_key: str = Depends(verify_api_key)
):
    """Add documents to the knowledge base"""
    try:
        result = rag_service.add_documents(documents)
        return result
    except Exception as e:
        logger.error(f"Failed to add documents: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to add documents: {str(e)}"
        )

@router.get("/search")
@rate_limit()
async def search_documents(
    request: Request,
    query: str = Query(..., description="Search query"),
    top_k: int = Query(5, ge=1, le=20, description="Number of results"),
    api_key: str = Depends(verify_api_key)
):
    """Search the knowledge base"""
    try:
        result = rag_service.search_documents(query, top_k)
        return result
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to search documents: {str(e)}"
        )

@router.post("/generate")
@rate_limit()
async def generate_response(
    request: Request,
    query: str = Query(..., description="Query for AI response"),
    use_context: bool = Query(True, description="Use RAG context"),
    api_key: str = Depends(verify_api_key)
):
    """Generate AI response with optional RAG context"""
    try:
        result = rag_service.generate_response(query, use_context)
        return result
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate response: {str(e)}"
        )
