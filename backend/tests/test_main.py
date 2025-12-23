import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_root_endpoint():
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "version" in data
    assert "status" in data


def test_health_endpoint():
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


def test_api_endpoints_exist():
    """Test that API endpoints are properly mounted"""
    # Test auth endpoints exist (should return 401 without auth)
    response = client.post("/api/v1/auth/token")
    assert response.status_code == 422  # Validation error, but endpoint exists

    # Test chat endpoint requires auth
    response = client.post("/api/v1/chat/")
    assert response.status_code == 401  # Unauthorized





