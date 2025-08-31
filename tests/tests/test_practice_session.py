from fastapi.testclient import TestClient
from unittest.mock import MagicMock, patch, AsyncMock
import pytest

from src.main import app
from src.models.practice_session import PracticeSession, PracticeSessionStatus
from datetime import datetime

client = TestClient(app)


def test_create_practice_session_with_in_progress_status():
    """Test that a practice session is created with status IN_PROGRESS"""
    # Test data
    practice_session_data = {
        "user_id": "test_user_123",
        "session_setup_id": "session_setup_456"
    }
    
    # Mock only the PracticeSessionRepo
    with patch('src.main.practice_session_repo') as mock_repo:
        
        # Mock the create method to return the practice session
        mock_repo.create = AsyncMock(return_value=None)        
        
        # Make the API call
        response = client.post('/practice-sessions', json=practice_session_data)
        
        # Assertions
        assert response.status_code == 201
        
        # Verify the repo create method was called
        mock_repo.create.assert_called_once()
                        
        # Verify the response contains the practice session data
        response_data = response.json()
        assert response_data["user_id"] == "test_user_123"
        assert response_data["session_setup_id"] == "session_setup_456"
        assert response_data["status"] == "in_progress"
        assert "id" in response_data
        assert "created_at" in response_data
