from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import List, Tuple
import logging
from app.models.models import ChatSession, ChatMessage
from app.api.v1.schemas.schemas import (
    ChatSessionCreate, 
    ChatSessionUpdate, 
    ChatSessionResponse,
    ChatMessageCreate, 
    ChatMessageResponse,
    PaginationParams
)

logger = logging.getLogger(__name__)

class ChatSessionService:
    @staticmethod
    def create_session(db: Session, session_data: ChatSessionCreate) -> ChatSessionResponse:
        """Create a new chat session"""
        logger.info(f"Creating session for user: {session_data.user_id}, title: {session_data.title}")
        try:
            session = ChatSession(
                user_id=session_data.user_id,
                title=session_data.title,
                is_favorite=session_data.is_favorite
            )
            db.add(session)
            db.commit()
            db.refresh(session)
            logger.info(f"Session created successfully with ID: {session.id}")
            return ChatSessionResponse.model_validate(session)
        except Exception as e:
            logger.error(f"Failed to create session for user {session_data.user_id}: {str(e)}", exc_info=True)
            raise
    
    @staticmethod
    def get_user_sessions(db: Session, user_id: str, favorite_only: bool = False) -> List[ChatSessionResponse]:
        """Get all sessions for a user"""
        logger.info(f"Retrieving sessions for user: {user_id}, favorite_only: {favorite_only}")
        query = db.query(ChatSession).filter(ChatSession.user_id == user_id)
        if favorite_only:
            query = query.filter(ChatSession.is_favorite.is_(True))
        
        sessions = query.order_by(desc(ChatSession.updated_at)).all()
        logger.info(f"Found {len(sessions)} sessions for user: {user_id}")
        return [ChatSessionResponse.model_validate(session) for session in sessions]
    
    @staticmethod
    def get_session(db: Session, session_id: int, user_id: str) -> ChatSessionResponse:
        """Get a specific session"""
        logger.info(f"Retrieving session {session_id} for user: {user_id}")
        session = db.query(ChatSession).filter(
            ChatSession.id == session_id,
            ChatSession.user_id == user_id
        ).first()
        
        if not session:
            logger.warning(f"Session {session_id} not found for user: {user_id}")
            raise ValueError("Session not found")
        
        logger.debug(f"Session {session_id} retrieved successfully")
        return ChatSessionResponse.model_validate(session)
    
    @staticmethod
    def update_session(db: Session, session_id: int, user_id: str, update_data: ChatSessionUpdate) -> ChatSessionResponse:
        """Update a session"""
        logger.info(f"Updating session {session_id} for user: {user_id}")
        session = db.query(ChatSession).filter(
            ChatSession.id == session_id,
            ChatSession.user_id == user_id
        ).first()
        
        if not session:
            logger.warning(f"Session {session_id} not found for user: {user_id}")
            raise ValueError("Session not found")
        
        if update_data.title is not None:
            logger.debug(f"Updating title from '{session.title}' to '{update_data.title}'")
            session.title = update_data.title
        if update_data.is_favorite is not None:
            logger.debug(f"Updating favorite status from {session.is_favorite} to {update_data.is_favorite}")
            session.is_favorite = update_data.is_favorite
        
        db.commit()
        db.refresh(session)
        logger.info(f"Session {session_id} updated successfully")
        return ChatSessionResponse.model_validate(session)
    
    @staticmethod
    def delete_session(db: Session, session_id: int, user_id: str) -> bool:
        """Delete a session and all its messages"""
        logger.info(f"Deleting session {session_id} for user: {user_id}")
        session = db.query(ChatSession).filter(
            ChatSession.id == session_id,
            ChatSession.user_id == user_id
        ).first()
        
        if not session:
            logger.warning(f"Session {session_id} not found for user: {user_id}")
            raise ValueError("Session not found")
        
        db.delete(session)
        db.commit()
        logger.info(f"Session {session_id} deleted successfully")
        return True

class ChatMessageService:
    @staticmethod
    def create_message(db: Session, message_data: ChatMessageCreate) -> ChatMessageResponse:
        """Create a new message"""
        logger.info(f"Creating message for session {message_data.session_id} from {message_data.sender}")
        try:
            message = ChatMessage(
                session_id=message_data.session_id,
                sender=message_data.sender,
                content=message_data.content,
                retrieved_context=message_data.retrieved_context
            )
            db.add(message)
            db.commit()
            db.refresh(message)
            logger.info(f"Message created successfully with ID: {message.id}")
            return ChatMessageResponse.model_validate(message)
        except Exception as e:
            logger.error(f"Failed to create message for session {message_data.session_id}: {str(e)}", exc_info=True)
            raise
    
    @staticmethod
    def get_session_messages(db: Session, session_id: int, user_id: str, pagination: PaginationParams) -> Tuple[List[ChatMessageResponse], int]:
        """Get messages for a session with pagination"""
        logger.info(f"Retrieving messages for session {session_id}, user: {user_id}, page: {pagination.page}, size: {pagination.size}")
        # Verify session belongs to user
        session = db.query(ChatSession).filter(
            ChatSession.id == session_id,
            ChatSession.user_id == user_id
        ).first()
        
        if not session:
            logger.warning(f"Session {session_id} not found for user: {user_id}")
            raise ValueError("Session not found")
        
        # Get total count
        total = db.query(ChatMessage).filter(ChatMessage.session_id == session_id).count()
        logger.debug(f"Total messages in session {session_id}: {total}")
        
        # Get paginated messages
        messages = db.query(ChatMessage).filter(
            ChatMessage.session_id == session_id
        ).order_by(ChatMessage.created_at).offset(
            (pagination.page - 1) * pagination.size
        ).limit(pagination.size).all()
        
        logger.info(f"Retrieved {len(messages)} messages for session {session_id}")
        return [ChatMessageResponse.model_validate(message) for message in messages], total