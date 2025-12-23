import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, AsyncMock
from app.main import app
from app.core.database import get_db


@pytest.fixture
def client():
    """Create test client"""
    return TestClient(app)


@pytest.fixture
def auth_token(client):
    """Get authentication token for tests"""
    # Mock login for testing
    with patch('app.services.chat_service.ChatService.process_message', new_callable=AsyncMock) as mock_process:
        mock_process.return_value = {
            "message": {"role": "assistant", "content": "Test response"},
            "conversation_id": "test-conv-123",
            "sentiment_analysis": {"overall_sentiment": "neutral"}
        }

        response = client.post("/api/v1/auth/token", data={
            "username": "testuser",
            "password": "testpass"
        })

        if response.status_code == 200:
            return response.json()["access_token"]
        return None


class TestAPIEndpoints:
    """Test API endpoints"""

    def test_root_endpoint(self, client):
        """Test root endpoint"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "AI Mental Health Chatbot" in data["message"]

    def test_health_endpoint(self, client):
        """Test health check endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "healthy"}

    def test_auth_token_endpoint(self, client):
        """Test authentication token endpoint"""
        response = client.post("/api/v1/auth/token", data={
            "username": "testuser",
            "password": "testpass"
        })
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "token_type" in data
        assert data["token_type"] == "bearer"

    def test_register_endpoint(self, client):
        """Test user registration endpoint"""
        response = client.post("/api/v1/auth/register", json={
            "username": "newuser",
            "email": "newuser@example.com",
            "password": "password123"
        })
        assert response.status_code == 200
        data = response.json()
        assert "id" in data
        assert data["username"] == "newuser"

    def test_chat_endpoint_requires_auth(self, client):
        """Test that chat endpoint requires authentication"""
        response = client.post("/api/v1/chat/", json={
            "message": "Hello"
        })
        assert response.status_code == 401

    def test_chat_endpoint_with_auth(self, client, auth_token):
        """Test chat endpoint with authentication"""
        if not auth_token:
            pytest.skip("Authentication not available")

        headers = {"Authorization": f"Bearer {auth_token}"}

        with patch('app.services.chat_service.ChatService.process_message', new_callable=AsyncMock) as mock_process:
            mock_process.return_value = {
                "message": {
                    "role": "assistant",
                    "content": "Hello! How can I help you today?",
                    "timestamp": "2024-01-01T12:00:00"
                },
                "conversation_id": "test-conv-123",
                "sentiment_analysis": {
                    "overall_sentiment": "neutral",
                    "detected_emotions": [],
                    "confidence": 0.8
                },
                "suggestions": ["How are you feeling?", "What's on your mind?"]
            }

            response = client.post("/api/v1/chat/", json={
                "message": "Hello"
            }, headers=headers)

            assert response.status_code == 200
            data = response.json()
            assert "message" in data
            assert "conversation_id" in data
            assert "sentiment_analysis" in data
            assert data["message"]["role"] == "assistant"

    def test_chat_with_existing_conversation(self, client, auth_token):
        """Test chat with existing conversation ID"""
        if not auth_token:
            pytest.skip("Authentication not available")

        headers = {"Authorization": f"Bearer {auth_token}"}

        with patch('app.services.chat_service.ChatService.process_message', new_callable=AsyncMock) as mock_process:
            mock_process.return_value = {
                "message": {"role": "assistant", "content": "I understand."},
                "conversation_id": "existing-conv-123",
                "sentiment_analysis": {"overall_sentiment": "negative"}
            }

            response = client.post("/api/v1/chat/", json={
                "message": "I'm feeling sad",
                "conversation_id": "existing-conv-123"
            }, headers=headers)

            assert response.status_code == 200
            data = response.json()
            assert data["conversation_id"] == "existing-conv-123"

    def test_get_conversations_requires_auth(self, client):
        """Test that get conversations requires authentication"""
        response = client.get("/api/v1/chat/conversations")
        assert response.status_code == 401

    def test_get_conversations_with_auth(self, client, auth_token):
        """Test getting user conversations"""
        if not auth_token:
            pytest.skip("Authentication not available")

        headers = {"Authorization": f"Bearer {auth_token}"}

        with patch('app.services.chat_service.ChatService.get_user_conversations', new_callable=AsyncMock) as mock_get:
            mock_get.return_value = [
                {
                    "conversation_id": "conv-1",
                    "title": "First conversation",
                    "created_at": "2024-01-01T10:00:00",
                    "updated_at": "2024-01-01T10:30:00",
                    "last_message": "Hello"
                }
            ]

            response = client.get("/api/v1/chat/conversations", headers=headers)

            assert response.status_code == 200
            data = response.json()
            assert isinstance(data, list)
            assert len(data) >= 0

    def test_get_specific_conversation(self, client, auth_token):
        """Test getting specific conversation"""
        if not auth_token:
            pytest.skip("Authentication not available")

        headers = {"Authorization": f"Bearer {auth_token}"}

        with patch('app.services.chat_service.ChatService.get_conversation', new_callable=AsyncMock) as mock_get:
            mock_get.return_value = {
                "conversation_id": "conv-123",
                "title": "Test conversation",
                "created_at": "2024-01-01T10:00:00",
                "updated_at": "2024-01-01T10:30:00",
                "messages": [
                    {"role": "user", "content": "Hello", "timestamp": "2024-01-01T10:00:00"},
                    {"role": "assistant", "content": "Hi!", "timestamp": "2024-01-01T10:01:00"}
                ]
            }

            response = client.get("/api/v1/chat/conversations/conv-123", headers=headers)

            assert response.status_code == 200
            data = response.json()
            assert data["conversation_id"] == "conv-123"
            assert "messages" in data

    def test_get_nonexistent_conversation(self, client, auth_token):
        """Test getting non-existent conversation"""
        if not auth_token:
            pytest.skip("Authentication not available")

        headers = {"Authorization": f"Bearer {auth_token}"}

        with patch('app.services.chat_service.ChatService.get_conversation', new_callable=AsyncMock) as mock_get:
            mock_get.return_value = None

            response = client.get("/api/v1/chat/conversations/non-existent", headers=headers)

            assert response.status_code == 404

    def test_delete_conversation(self, client, auth_token):
        """Test deleting a conversation"""
        if not auth_token:
            pytest.skip("Authentication not available")

        headers = {"Authorization": f"Bearer {auth_token}"}

        with patch('app.services.chat_service.ChatService.delete_conversation', new_callable=AsyncMock) as mock_delete:
            mock_delete.return_value = True

            response = client.delete("/api/v1/chat/conversations/conv-123", headers=headers)

            assert response.status_code == 200
            data = response.json()
            assert "message" in data

    def test_delete_nonexistent_conversation(self, client, auth_token):
        """Test deleting non-existent conversation"""
        if not auth_token:
            pytest.skip("Authentication not available")

        headers = {"Authorization": f"Bearer {auth_token}"}

        with patch('app.services.chat_service.ChatService.delete_conversation', new_callable=AsyncMock) as mock_delete:
            mock_delete.return_value = False

            response = client.delete("/api/v1/chat/conversations/non-existent", headers=headers)

            assert response.status_code == 404

    def test_submit_feedback(self, client, auth_token):
        """Test submitting feedback"""
        if not auth_token:
            pytest.skip("Authentication not available")

        headers = {"Authorization": f"Bearer {auth_token}"}

        with patch('app.services.chat_service.ChatService.submit_feedback', new_callable=AsyncMock) as mock_feedback:
            mock_feedback.return_value = True

            response = client.post("/api/v1/chat/conversations/conv-123/feedback",
                                 json={"rating": 5, "comments": "Great help!"},
                                 headers=headers)

            assert response.status_code == 200
            data = response.json()
            assert "message" in data

    def test_cors_headers(self, client):
        """Test CORS headers are present"""
        response = client.options("/api/v1/chat/", headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "POST"
        })

        assert "access-control-allow-origin" in response.headers
        assert "access-control-allow-methods" in response.headers

    def test_invalid_json_handling(self, client, auth_token):
        """Test handling of invalid JSON"""
        if not auth_token:
            pytest.skip("Authentication not available")

        headers = {"Authorization": f"Bearer {auth_token}"}

        response = client.post("/api/v1/chat/",
                             data="invalid json",
                             headers=headers)

        assert response.status_code == 422  # Validation error





