from fastapi.testclient import TestClient
from unittest.mock import patch, AsyncMock

from src.main import app
from src.models.user import User

client = TestClient(app)


def test_create_practice_session_with_in_progress_status():
    """Test that a practice session is created with status IN_PROGRESS"""
    # Test data
    practice_session_data = {
        "user_id": "test_user_123",
        "session_setup_id": "session_setup_456"
    }
    
    # Create a mock user that would be returned by users_repo.get
    mock_user = User(
        id="test_user_123",
        username="testuser",
        password="hashed_password"
    )
    
    # Mock both repositories
    with patch('src.main.practice_session_repo') as mock_practice_repo, \
         patch('src.main.users_repo') as mock_users_repo:
        
        # Mock the practice session repo create method
        mock_practice_repo.create = AsyncMock(return_value=None)
        
        # Mock the users repo get method to return the mock user
        mock_users_repo.get = AsyncMock(return_value=mock_user)
        
        # Make the API call
        response = client.post('/practice-sessions', json=practice_session_data)
        
        # Assertions
        assert response.status_code == 201
        
        # Verify the practice session repo create method was called
        mock_practice_repo.create.assert_called_once()
        
        # Verify the users repo get method was called with the correct user_id
        mock_users_repo.get.assert_called_once_with("test_user_123")
                        
        # Verify the response contains the practice session data
        response_data = response.json()
        assert response_data["user_id"] == "test_user_123"
        assert response_data["session_setup_id"] == "session_setup_456"
        assert response_data["status"] == "in_progress"
        assert "id" in response_data
        assert "created_at" in response_data


def test_create_practice_session_invlid_user_id():
    """Test that API returns HTTP 400 when user_id is invalid"""
    # Test data without user_id
    practice_session_data = {
        "session_setup_id": "session_setup_456",
        "user_id": "invalid_user_id"
    }
    
    with patch('src.main.practice_session_repo') as mock_practice_repo, \
         patch('src.main.users_repo') as mock_users_repo:
                
        # Mock the users repo get method to return the mock user
        mock_users_repo.get = AsyncMock(return_value=None)

        # Make the API call
        response = client.post('/practice-sessions', json=practice_session_data)
        
        # Assertions
        assert response.status_code == 400
        response_data = response.json()
        assert "invalid" in response_data["detail"]
