import pytest
from unittest.mock import patch, MagicMock, AsyncMock
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.services.chat_service import ChatService
from app.models.conversation import Base
from app.core.database import get_db


@pytest.fixture
def db_session():
    """Create in-memory database session for testing"""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def chat_service(db_session):
    """Create ChatService instance with test database"""
    return ChatService(db_session)


class TestChatService:
    """Test ChatService functionality"""

    @pytest.mark.asyncio
    async def test_process_message_new_conversation(self, chat_service):
        """Test processing message for new conversation"""
        user_id = 1
        message = "Hello, I'm feeling anxious"

        # Mock agent methods
        with patch.object(chat_service.agent, 'analyze_sentiment', new_callable=AsyncMock) as mock_sentiment, \
             patch.object(chat_service.agent, 'generate_response', new_callable=AsyncMock) as mock_response, \
             patch.object(chat_service.agent, 'get_suggestions', new_callable=AsyncMock) as mock_suggestions:

            mock_sentiment.return_value = {
                "overall_sentiment": "negative",
                "detected_emotions": ["anxious"],
                "confidence": 0.8
            }
            mock_response.return_value = "I understand you're feeling anxious. Would you like to talk about it?"
            mock_suggestions.return_value = ["What triggered this anxiety?", "Have you tried deep breathing?"]

            result = await chat_service.process_message(user_id, message)

            assert result["conversation_id"] is not None
            assert result["message"]["role"] == "assistant"
            assert result["message"]["content"] == "I understand you're feeling anxious. Would you like to talk about it?"
            assert "sentiment_analysis" in result
            assert result["sentiment_analysis"]["overall_sentiment"] == "negative"

    @pytest.mark.asyncio
    async def test_process_message_existing_conversation(self, chat_service):
        """Test processing message for existing conversation"""
        user_id = 1
        conversation_id = "test-conv-123"
        message = "I'm still feeling anxious"

        # Create existing conversation in database
        from app.models.conversation import Conversation
        conversation = Conversation(
            id=conversation_id,
            user_id=user_id,
            title="Test conversation"
        )
        chat_service.db.add(conversation)
        chat_service.db.commit()

        # Mock agent methods
        with patch.object(chat_service.agent, 'analyze_sentiment', new_callable=AsyncMock) as mock_sentiment, \
             patch.object(chat_service.agent, 'generate_response', new_callable=AsyncMock) as mock_response, \
             patch.object(chat_service.agent, 'get_suggestions', new_callable=AsyncMock) as mock_suggestions:

            mock_sentiment.return_value = {"overall_sentiment": "negative"}
            mock_response.return_value = "That sounds difficult."
            mock_suggestions.return_value = ["What helps you feel better?"]

            result = await chat_service.process_message(user_id, message, conversation_id)

            assert result["conversation_id"] == conversation_id
            assert result["message"]["role"] == "assistant"

    @pytest.mark.asyncio
    async def test_get_user_conversations(self, chat_service):
        """Test getting user conversations"""
        user_id = 1

        # Create test conversations
        from app.models.conversation import Conversation, Message
        from datetime import datetime

        conv1 = Conversation(
            id="conv-1",
            user_id=user_id,
            title="First conversation",
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        conv2 = Conversation(
            id="conv-2",
            user_id=user_id,
            title="Second conversation",
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )

        chat_service.db.add(conv1)
        chat_service.db.add(conv2)
        chat_service.db.commit()

        # Add messages to conversations
        msg1 = Message(
            id="msg-1",
            conversation_id="conv-1",
            role="user",
            content="Hello",
            timestamp=datetime.utcnow()
        )
        msg2 = Message(
            id="msg-2",
            conversation_id="conv-2",
            role="user",
            content="Hi there",
            timestamp=datetime.utcnow()
        )

        chat_service.db.add(msg1)
        chat_service.db.add(msg2)
        chat_service.db.commit()

        conversations = await chat_service.get_user_conversations(user_id)

        assert len(conversations) == 2
        assert conversations[0]["conversation_id"] in ["conv-1", "conv-2"]
        assert "title" in conversations[0]
        assert "created_at" in conversations[0]

    @pytest.mark.asyncio
    async def test_get_conversation_full(self, chat_service):
        """Test getting full conversation with messages"""
        user_id = 1
        conversation_id = "test-conv-full"

        # Create conversation and messages
        from app.models.conversation import Conversation, Message
        from datetime import datetime

        conversation = Conversation(
            id=conversation_id,
            user_id=user_id,
            title="Full test conversation",
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        chat_service.db.add(conversation)

        messages = [
            Message(id="msg-1", conversation_id=conversation_id, role="user", content="Hello", timestamp=datetime.utcnow()),
            Message(id="msg-2", conversation_id=conversation_id, role="assistant", content="Hi!", timestamp=datetime.utcnow()),
            Message(id="msg-3", conversation_id=conversation_id, role="user", content="I'm sad", timestamp=datetime.utcnow()),
        ]

        for msg in messages:
            chat_service.db.add(msg)
        chat_service.db.commit()

        result = await chat_service.get_conversation(conversation_id, user_id)

        assert result is not None
        assert result["conversation_id"] == conversation_id
        assert len(result["messages"]) == 3
        assert result["messages"][0]["role"] == "user"
        assert result["messages"][1]["role"] == "assistant"

    @pytest.mark.asyncio
    async def test_get_conversation_not_found(self, chat_service):
        """Test getting non-existent conversation"""
        result = await chat_service.get_conversation("non-existent", 1)
        assert result is None

    @pytest.mark.asyncio
    async def test_delete_conversation(self, chat_service):
        """Test deleting a conversation"""
        user_id = 1
        conversation_id = "delete-test"

        # Create conversation and messages
        from app.models.conversation import Conversation, Message

        conversation = Conversation(
            id=conversation_id,
            user_id=user_id,
            title="Delete test"
        )
        chat_service.db.add(conversation)

        message = Message(
            id="del-msg-1",
            conversation_id=conversation_id,
            role="user",
            content="Test"
        )
        chat_service.db.add(message)
        chat_service.db.commit()

        # Delete conversation
        result = await chat_service.delete_conversation(conversation_id, user_id)
        assert result is True

        # Verify deletion
        deleted_conv = await chat_service.get_conversation(conversation_id, user_id)
        assert deleted_conv is None

    @pytest.mark.asyncio
    async def test_delete_conversation_not_found(self, chat_service):
        """Test deleting non-existent conversation"""
        result = await chat_service.delete_conversation("non-existent", 1)
        assert result is False

    def test_conversation_title_generation(self, chat_service):
        """Test conversation title generation"""
        test_cases = [
            ("I'm feeling really anxious about work", "I'm feeling really anxious"),
            ("Hello there!", "Hello there!"),
            ("This is a very long message that should be truncated because it's too long for a title", "This is a very long message")
        ]

        for message, expected_start in test_cases:
            title = chat_service._generate_conversation_title(message)
            assert title.startswith(expected_start[:20]) or len(title) <= 50

    def test_conversation_history_context(self, chat_service):
        """Test conversation history context building"""
        conversation_id = "context-test"

        # Create messages in database
        from app.models.conversation import Message
        from datetime import datetime

        messages = [
            Message(id="ctx-1", conversation_id=conversation_id, role="user", content="Hello", timestamp=datetime.utcnow()),
            Message(id="ctx-2", conversation_id=conversation_id, role="assistant", content="Hi!", timestamp=datetime.utcnow()),
            Message(id="ctx-3", conversation_id=conversation_id, role="user", content="I'm worried", timestamp=datetime.utcnow()),
        ]

        for msg in messages:
            chat_service.db.merge(msg)
        chat_service.db.commit()

        history = chat_service._get_conversation_history(conversation_id)

        assert len(history) <= 10  # Should limit to last 10 messages
        assert all("role" in msg and "content" in msg for msg in history)
