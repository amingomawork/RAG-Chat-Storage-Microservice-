from fastapi import APIRouter, Depends, HTTPException, status, Query, Request
from sqlalchemy.orm import Session
from typing import List
from app.core.database.connection import get_db
from app.api.v1.schemas.schemas import (
    ChatSessionCreate, 
    ChatSessionUpdate, 
    ChatSessionResponse
)
from app.core.auth.auth import verify_api_key
from app.api.v1.services.services import ChatSessionService
from app.core.middleware.rate_limiter import rate_limit

router = APIRouter(tags=["sessions"])

@router.post("/", response_model=ChatSessionResponse)
@rate_limit()
async def create_session(
    request: Request,
    session_data: ChatSessionCreate,
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Create a new chat session"""
    try:
        session = ChatSessionService.create_session(db, session_data)
        return session
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create session: {str(e)}"
        )

@router.get("/", response_model=List[ChatSessionResponse])
@rate_limit()
async def get_user_sessions(
    request: Request,
    user_id: str = Query(..., description="User ID"),
    favorite_only: bool = Query(False, description="Filter only favorite sessions"),
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Get all sessions for a user"""
    try:
        sessions = ChatSessionService.get_user_sessions(db, user_id, favorite_only)
        return sessions
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve sessions: {str(e)}"
        )

@router.get("/{session_id}", response_model=ChatSessionResponse)
@rate_limit()
async def get_session(
    request: Request,
    session_id: int,
    user_id: str = Query(..., description="User ID"),
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Get a specific session"""
    try:
        session = ChatSessionService.get_session(db, session_id, user_id)
        return session
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve session: {str(e)}"
        )

@router.put("/{session_id}", response_model=ChatSessionResponse)
@rate_limit()
async def update_session(
    request: Request,
    session_id: int,
    update_data: ChatSessionUpdate,
    user_id: str = Query(..., description="User ID"),
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Update a session (rename or mark as favorite)"""
    try:
        session = ChatSessionService.update_session(db, session_id, user_id, update_data)
        return session
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update session: {str(e)}"
        )

@router.delete("/{session_id}")
@rate_limit()
async def delete_session(
    request: Request,
    session_id: int,
    user_id: str = Query(..., description="User ID"),
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Delete a session and all its messages"""
    try:
        ChatSessionService.delete_session(db, session_id, user_id)
        return {"message": f"Session {session_id} deleted successfully"}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete session: {str(e)}"
        )