"""
Service Layer Tests using pytest
"""
import pytest
from unittest.mock import Mock, patch
from sqlalchemy.orm import Session
from app.api.v1.services.services import ChatSessionService, ChatMessageService
from app.api.v1.schemas.schemas import (
    ChatSessionCreate, ChatSessionUpdate, ChatMessageCreate
)

class TestChatSessionService:
    """Test ChatSessionService functionality"""
    
    @pytest.fixture
    def mock_db(self):
        """Mock database session"""
        return Mock(spec=Session)
    
    @pytest.fixture
    def session_service(self):
        """ChatSessionService class"""
        return ChatSessionService
    
    def test_create_session_success(self, session_service, mock_db):
        """Test successful session creation"""
        # Mock data
        session_data = ChatSessionCreate(
            user_id="test_user",
            title="Test Session",
            is_favorite=False
        )
        
        # Mock database operations
        mock_session = Mock()
        mock_session.id = 1
        mock_session.user_id = "test_user"
        mock_session.title = "Test Session"
        mock_session.is_favorite = False
        mock_session.created_at = "2023-01-01T00:00:00"
        mock_session.updated_at = "2023-01-01T00:00:00"
        
        mock_db.add.return_value = None
        mock_db.commit.return_value = None
        mock_db.refresh.return_value = None
        
        # Mock the actual model creation
        with patch('app.api.v1.services.services.ChatSession') as mock_model_class:
            mock_model_class.return_value = mock_session
            result = session_service.create_session(mock_db, session_data)
        
        assert result.user_id == "test_user"
        assert result.title == "Test Session"
        assert result.is_favorite is False
        mock_db.add.assert_called_once()
        mock_db.commit.assert_called_once()
        mock_db.refresh.assert_called_once()
    
    def test_get_sessions_by_user(self, session_service, mock_db):
        """Test getting sessions by user ID"""
        # Mock query result
        mock_sessions = [
            Mock(id=1, user_id="test_user", title="Session 1", is_favorite=False, created_at="2023-01-01T00:00:00", updated_at="2023-01-01T00:00:00"),
            Mock(id=2, user_id="test_user", title="Session 2", is_favorite=True, created_at="2023-01-01T00:00:00", updated_at="2023-01-01T00:00:00")
        ]
        
        mock_query = Mock()
        mock_query.filter.return_value.order_by.return_value.all.return_value = mock_sessions
        mock_db.query.return_value = mock_query
        
        result = session_service.get_user_sessions(mock_db, "test_user")
        
        assert len(result) == 2
        mock_db.query.assert_called_once()
    
    def test_update_session(self, session_service, mock_db):
        """Test updating a session"""
        # Mock existing session
        mock_session = Mock()
        mock_session.id = 1
        mock_session.user_id = "test_user"
        mock_session.title = "Old Title"
        mock_session.is_favorite = False
        mock_session.created_at = "2023-01-01T00:00:00"
        mock_session.updated_at = "2023-01-01T00:00:00"
        
        mock_query = Mock()
        mock_query.filter.return_value.first.return_value = mock_session
        mock_db.query.return_value = mock_query
        
        update_data = ChatSessionUpdate(
            title="New Title",
            is_favorite=True
        )
        
        result = session_service.update_session(mock_db, 1, "test_user", update_data)
        
        assert result.title == "New Title"
        assert result.is_favorite is True
        mock_db.commit.assert_called_once()
    
    def test_delete_session(self, session_service, mock_db):
        """Test deleting a session"""
        # Mock existing session
        mock_session = Mock()
        mock_session.id = 1
        
        mock_query = Mock()
        mock_query.filter.return_value.first.return_value = mock_session
        mock_db.query.return_value = mock_query
        
        result = session_service.delete_session(mock_db, 1, "test_user")
        
        assert result is True
        mock_db.delete.assert_called_once_with(mock_session)
        mock_db.commit.assert_called_once()

class TestChatMessageService:
    """Test ChatMessageService functionality"""
    
    @pytest.fixture
    def mock_db(self):
        """Mock database session"""
        return Mock(spec=Session)
    
    @pytest.fixture
    def message_service(self):
        """ChatMessageService class"""
        return ChatMessageService
    
    def test_create_message_success(self, message_service, mock_db):
        """Test successful message creation"""
        # Mock data
        message_data = ChatMessageCreate(
            session_id=1,
            sender="user",
            content="Test message"
        )
        
        # Mock database operations
        mock_message = Mock()
        mock_message.id = 1
        mock_message.session_id = 1
        mock_message.content = "Test message"
        mock_message.sender = "user"
        mock_message.retrieved_context = {}
        mock_message.created_at = "2023-01-01T00:00:00"
        
        mock_db.add.return_value = None
        mock_db.commit.return_value = None
        mock_db.refresh.return_value = None
        
        with patch('app.api.v1.services.services.ChatMessage', return_value=mock_message):
            result = message_service.create_message(mock_db, message_data)
        
        assert result.session_id == 1
        assert result.content == "Test message"
        assert result.sender == "user"
        mock_db.add.assert_called_once()
        mock_db.commit.assert_called_once()
        mock_db.refresh.assert_called_once()
    
    def test_get_messages_by_session(self, message_service, mock_db):
        """Test getting messages by session ID"""
        from app.api.v1.schemas.schemas import PaginationParams
        
        # Mock query result
        mock_messages = [
            Mock(id=1, session_id=1, content="Message 1", sender="user", retrieved_context={}, created_at="2023-01-01T00:00:00"),
            Mock(id=2, session_id=1, content="Message 2", sender="assistant", retrieved_context={}, created_at="2023-01-01T00:00:00")
        ]
        
        mock_query = Mock()
        mock_query.filter.return_value.order_by.return_value.offset.return_value.limit.return_value.all.return_value = mock_messages
        mock_db.query.return_value = mock_query
        
        pagination = PaginationParams(page=1, size=10)
        result, total = message_service.get_session_messages(mock_db, 1, "test_user", pagination)
        
        assert len(result) == 2
        # The service makes multiple queries (session verification, count, and messages)
        assert mock_db.query.call_count >= 1

class TestRAGService:
    """Test RAG service functionality"""
    
    @pytest.fixture
    def rag_service(self):
        """RAG service instance"""
        from app.rag_service import RAGService
        return RAGService()
    
    def test_rag_service_initialization(self, rag_service):
        """Test RAG service initialization"""
        assert rag_service is not None
        # Should have ChromaDB client or fallback
        assert hasattr(rag_service, 'chroma_client') or hasattr(rag_service, 'documents')
    
    def test_add_documents_fallback(self, rag_service):
        """Test adding documents with fallback storage"""
        from app.api.v1.schemas.schemas import DocumentCreate
        
        documents = [
            DocumentCreate(title="Test Doc", content="Test content")
        ]
        
        # Test with fallback storage
        if hasattr(rag_service, 'documents'):
            result = rag_service.add_documents(documents)
            assert result['status'] == 'success'
            assert len(rag_service.documents) == 1
    
    def test_search_documents_fallback(self, rag_service):
        """Test searching documents with fallback storage"""
        if hasattr(rag_service, 'documents'):
            # Add a document first
            from app.api.v1.schemas.schemas import DocumentCreate
            documents = [DocumentCreate(title="Test", content="Python programming")]
            rag_service.add_documents(documents)
            
            # Search for documents
            results = rag_service.search_documents("Python", limit=5)
            assert 'results' in results
            assert isinstance(results['results'], list)
