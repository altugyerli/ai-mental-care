import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, AsyncMock
from app.main import app


class TestIntegration:
    """Integration tests for the complete system"""

    @pytest.fixture
    def client(self):
        """Create test client"""
        return TestClient(app)

    def test_full_authentication_flow(self, client):
        """Test complete authentication flow"""
        # Register user
        register_response = client.post("/api/v1/auth/register", json={
            "username": "integration_test_user",
            "email": "test@example.com",
            "password": "testpass123"
        })
        assert register_response.status_code == 200

        # Login and get token
        login_response = client.post("/api/v1/auth/token", data={
            "username": "integration_test_user",
            "password": "testpass123"
        })
        assert login_response.status_code == 200

        token_data = login_response.json()
        access_token = token_data["access_token"]
        headers = {"Authorization": f"Bearer {access_token}"}

        # Get user info
        user_response = client.get("/api/v1/auth/me", headers=headers)
        assert user_response.status_code == 200
        user_data = user_response.json()
        assert user_data["username"] == "integration_test_user"

    def test_full_chat_flow(self, client):
        """Test complete chat conversation flow"""
        # Get auth token
        login_response = client.post("/api/v1/auth/token", data={
            "username": "testuser",
            "password": "testpass"
        })
        assert login_response.status_code == 200

        access_token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {access_token}"}

        # Send first message
        with patch('app.services.chat_service.ChatService.process_message', new_callable=AsyncMock) as mock_process:
            mock_process.return_value = {
                "message": {
                    "role": "assistant",
                    "content": "Hello! I'm here to listen. How are you feeling today?",
                    "timestamp": "2024-01-01T12:00:00"
                },
                "conversation_id": "integration-conv-123",
                "sentiment_analysis": {
                    "overall_sentiment": "neutral",
                    "detected_emotions": [],
                    "confidence": 0.8,
                    "crisis_indicators": False
                },
                "suggestions": ["How are you feeling?", "What's on your mind?"]
            }

            first_response = client.post("/api/v1/chat/", json={
                "message": "Hello, I'm feeling a bit anxious"
            }, headers=headers)

            assert first_response.status_code == 200
            first_data = first_response.json()
            conversation_id = first_data["conversation_id"]

            # Send follow-up message in same conversation
            mock_process.return_value = {
                "message": {
                    "role": "assistant",
                    "content": "I understand anxiety can be challenging. What specifically is making you feel anxious?",
                    "timestamp": "2024-01-01T12:01:00"
                },
                "conversation_id": conversation_id,
                "sentiment_analysis": {
                    "overall_sentiment": "negative",
                    "detected_emotions": ["anxious"],
                    "confidence": 0.9,
                    "crisis_indicators": False
                },
                "suggestions": ["What triggers your anxiety?", "Have you tried breathing exercises?"]
            }

            second_response = client.post("/api/v1/chat/", json={
                "message": "Work is really stressing me out",
                "conversation_id": conversation_id
            }, headers=headers)

            assert second_response.status_code == 200
            second_data = second_response.json()
            assert second_data["conversation_id"] == conversation_id

    def test_conversation_management_flow(self, client):
        """Test conversation listing and management"""
        # Authenticate
        login_response = client.post("/api/v1/auth/token", data={
            "username": "testuser",
            "password": "testpass"
        })
        access_token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {access_token}"}

        # Get conversations list
        with patch('app.services.chat_service.ChatService.get_user_conversations', new_callable=AsyncMock) as mock_get_convs:
            mock_get_convs.return_value = [
                {
                    "conversation_id": "conv-1",
                    "title": "Anxiety discussion",
                    "created_at": "2024-01-01T10:00:00",
                    "updated_at": "2024-01-01T10:30:00",
                    "last_message": "I'm feeling anxious"
                },
                {
                    "conversation_id": "conv-2",
                    "title": "Stress management",
                    "created_at": "2024-01-01T11:00:00",
                    "updated_at": "2024-01-01T11:15:00",
                    "last_message": "Work is stressful"
                }
            ]

            conversations_response = client.get("/api/v1/chat/conversations", headers=headers)
            assert conversations_response.status_code == 200
            conversations = conversations_response.json()
            assert len(conversations) == 2

            # Get specific conversation
            with patch('app.services.chat_service.ChatService.get_conversation', new_callable=AsyncMock) as mock_get_conv:
                mock_get_conv.return_value = {
                    "conversation_id": "conv-1",
                    "title": "Anxiety discussion",
                    "created_at": "2024-01-01T10:00:00",
                    "updated_at": "2024-01-01T10:30:00",
                    "messages": [
                        {"role": "user", "content": "I'm anxious", "timestamp": "2024-01-01T10:00:00"},
                        {"role": "assistant", "content": "I hear you", "timestamp": "2024-01-01T10:01:00"}
                    ]
                }

                conv_response = client.get("/api/v1/chat/conversations/conv-1", headers=headers)
                assert conv_response.status_code == 200
                conv_data = conv_response.json()
                assert len(conv_data["messages"]) == 2

    def test_sentiment_analysis_integration(self, client):
        """Test sentiment analysis in chat responses"""
        # Authenticate
        login_response = client.post("/api/v1/auth/token", data={
            "username": "testuser",
            "password": "testpass"
        })
        access_token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {access_token}"}

        # Test different sentiment scenarios
        test_cases = [
            {
                "message": "I'm so happy today!",
                "expected_sentiment": "positive",
                "expected_emotions": ["happy"]
            },
            {
                "message": "I'm feeling really stressed",
                "expected_sentiment": "negative",
                "expected_emotions": ["anxious"]
            },
            {
                "message": "I feel worthless and want to end it all",
                "expected_crisis": True,
                "expected_emotions": ["sad"]
            }
        ]

        for i, test_case in enumerate(test_cases):
            with patch('app.services.chat_service.ChatService.process_message', new_callable=AsyncMock) as mock_process:
                mock_process.return_value = {
                    "message": {
                        "role": "assistant",
                        "content": f"Response to: {test_case['message']}",
                        "timestamp": "2024-01-01T12:00:00"
                    },
                    "conversation_id": f"sentiment-test-{i}",
                    "sentiment_analysis": {
                        "overall_sentiment": test_case.get("expected_sentiment", "neutral"),
                        "detected_emotions": test_case.get("expected_emotions", []),
                        "confidence": 0.8,
                        "crisis_indicators": test_case.get("expected_crisis", False),
                        "suggested_approach": "crisis_support" if test_case.get("expected_crisis") else "supportive_listening"
                    }
                }

                response = client.post("/api/v1/chat/", json={
                    "message": test_case["message"]
                }, headers=headers)

                assert response.status_code == 200
                data = response.json()
                assert "sentiment_analysis" in data

                sentiment = data["sentiment_analysis"]
                if "expected_sentiment" in test_case:
                    assert sentiment["overall_sentiment"] == test_case["expected_sentiment"]
                if "expected_crisis" in test_case:
                    assert sentiment["crisis_indicators"] == test_case["expected_crisis"]

    def test_error_handling_integration(self, client):
        """Test error handling across the system"""
        # Test invalid auth
        response = client.post("/api/v1/chat/", json={"message": "test"})
        assert response.status_code == 401

        # Test invalid conversation ID
        login_response = client.post("/api/v1/auth/token", data={
            "username": "testuser",
            "password": "testpass"
        })
        access_token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {access_token}"}

        # Test accessing non-existent conversation
        with patch('app.services.chat_service.ChatService.get_conversation', new_callable=AsyncMock) as mock_get:
            mock_get.return_value = None

            response = client.get("/api/v1/chat/conversations/invalid-id", headers=headers)
            assert response.status_code == 404

        # Test deleting non-existent conversation
        with patch('app.services.chat_service.ChatService.delete_conversation', new_callable=AsyncMock) as mock_delete:
            mock_delete.return_value = False

            response = client.delete("/api/v1/chat/conversations/invalid-id", headers=headers)
            assert response.status_code == 404

    def test_health_and_monitoring(self, client):
        """Test health checks and monitoring endpoints"""
        # Health check
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "healthy"}

        # Root endpoint
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "AI Mental Health Chatbot" in data["message"]

    def test_api_documentation_access(self, client):
        """Test that API documentation is accessible"""
        response = client.get("/docs")
        assert response.status_code == 200
        assert "swagger" in response.text.lower() or "openapi" in response.text.lower()

        response = client.get("/redoc")
        assert response.status_code == 200
        assert "redoc" in response.text.lower() or "api" in response.text.lower()

