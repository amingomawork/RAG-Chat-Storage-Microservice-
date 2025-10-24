from fastapi import APIRouter, Depends, HTTPException, status, Query, Request
from sqlalchemy.orm import Session
import math
from app.core.database.connection import get_db
from app.api.v1.schemas.schemas import (
    ChatMessageCreate,
    ChatMessageResponse,
    PaginationParams,
    PaginatedResponse
)
from app.core.auth.auth import verify_api_key
from app.api.v1.services.services import ChatMessageService
from app.core.middleware.rate_limiter import rate_limit

router = APIRouter(tags=["messages"])

@router.post("/", response_model=ChatMessageResponse)
@rate_limit()
async def create_message(
    request: Request,
    message_data: ChatMessageCreate,
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Create a new message"""
    try:
        message = ChatMessageService.create_message(db, message_data)
        return message
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create message: {str(e)}"
        )

@router.get("/session/{session_id}", response_model=PaginatedResponse)
@rate_limit()
async def get_session_messages(
    request: Request,
    session_id: int,
    user_id: str = Query(..., description="User ID"),
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(20, ge=1, le=100, description="Page size"),
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Get messages for a session with pagination"""
    try:
        pagination = PaginationParams(page=page, size=size)
        messages, total = ChatMessageService.get_session_messages(db, session_id, user_id, pagination)
        
        total_pages = math.ceil(total / pagination.size)
        
        return PaginatedResponse(
            items=messages,
            total=total,
            page=page,
            size=size,
            total_pages=total_pages
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve messages: {str(e)}"
        )