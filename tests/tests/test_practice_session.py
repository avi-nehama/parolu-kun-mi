import os
# Set test mode before any imports
os.environ["TEST_MODE"] = "true"
os.environ["S3_BUCKET_NAME"] = "mock"
os.environ["MEMORY_TYPE"] = "memory"

from fastapi.testclient import TestClient
from unittest.mock import patch, AsyncMock

from src.main import app
from src.users.user import User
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
    
    with patch('src.main.users_repo') as mock_users_repo:
                
        # Mock the users repo get method to return the mock user
        mock_users_repo.get = AsyncMock(return_value=None)

        # Make the API call
        response = client.post('/practice-sessions', json=practice_session_data)
        
        # Assertions
        assert response.status_code == 400
        response_data = response.json()
        assert "invalid" in response_data["detail"]


def test_update_completed_practice_session_returns_400():
    """Test that updating a completed practice session returns HTTP 400"""
    # Test data
    user_id = "test_user_123"
    practice_session_id = "session_456"
    new_status = "paused"
    
    # Create a mock completed practice session
    mock_completed_session = PracticeSession(
        id=practice_session_id,
        user_id=user_id,
        session_setup_id="session_setup_789",
        status=PracticeSessionStatus.COMPLETED,
        created_at=datetime.now().isoformat()
    )
    
    with patch('src.main.practice_session_repo') as mock_practice_repo:
        # Mock the practice session repo get method to return the completed session
        mock_practice_repo.get = AsyncMock(return_value=mock_completed_session)
        mock_practice_repo.update_status = AsyncMock(return_value=None)
        
        # Make the API call to update status
        response = client.put(f'/practice-sessions/{practice_session_id}/status?status={new_status}&user_id={user_id}')
        
        # Assertions
        assert response.status_code == 400
        response_data = response.json()
        assert "completed" in response_data["detail"].lower()
        assert "cannot be modified" in response_data["detail"].lower()
        
        # Verify that update_status was not called
        mock_practice_repo.update_status.assert_not_called()


def test_update_in_progress_practice_session_succeeds():
    """Test that updating an in-progress practice session succeeds"""
    # Test data
    user_id = "test_user_123"
    practice_session_id = "session_456"
    new_status = "paused"
    
    # Create a mock in-progress practice session
    mock_in_progress_session = PracticeSession(
        id=practice_session_id,
        user_id=user_id,
        session_setup_id="session_setup_789",
        status=PracticeSessionStatus.IN_PROGRESS,
        created_at=datetime.now().isoformat()
    )
    
    # Create a mock updated session
    mock_updated_session = PracticeSession(
        id=practice_session_id,
        user_id=user_id,
        session_setup_id="session_setup_789",
        status=PracticeSessionStatus.PAUSED,
        created_at=datetime.now().isoformat()
    )
    
    with patch('src.main.practice_session_repo') as mock_practice_repo:
        # Mock the practice session repo methods
        # The service calls get() twice: once to check current status, once to return updated session
        mock_practice_repo.get = AsyncMock(side_effect=[mock_in_progress_session, mock_updated_session])
        mock_practice_repo.update_status = AsyncMock(return_value=None)
        
        # Make the API call to update status
        response = client.put(f'/practice-sessions/{practice_session_id}/status?status={new_status}&user_id={user_id}')
        
        # Assertions
        assert response.status_code == 200
        response_data = response.json()
        assert response_data["id"] == practice_session_id
        assert response_data["status"] == new_status
        
        # Verify that update_status was called with correct parameters
        mock_practice_repo.update_status.assert_called_once_with(user_id, practice_session_id, new_status)
        # Verify that get was called twice
        assert mock_practice_repo.get.call_count == 2


def test_update_practice_session_invalid_status_returns_400():
    """Test that updating a practice session with invalid status returns HTTP 400"""
    # Test data
    user_id = "test_user_123"
    practice_session_id = "session_456"
    invalid_status = "invalid_status"
    
    # Create a mock in-progress practice session
    mock_in_progress_session = PracticeSession(
        id=practice_session_id,
        user_id=user_id,
        session_setup_id="session_setup_789",
        status=PracticeSessionStatus.IN_PROGRESS,
        created_at=datetime.now().isoformat()
    )
    
    with patch('src.main.practice_session_repo') as mock_practice_repo:
        # Mock the practice session repo get method to return the in-progress session
        mock_practice_repo.get = AsyncMock(return_value=mock_in_progress_session)
        mock_practice_repo.update_status = AsyncMock(return_value=None)
        
        # Make the API call to update status with invalid status
        response = client.put(f'/practice-sessions/{practice_session_id}/status?status={invalid_status}&user_id={user_id}')
        
        # Assertions
        assert response.status_code == 400
        response_data = response.json()
        assert "invalid" in response_data["detail"].lower()
        
        # Verify that update_status was not called
        mock_practice_repo.update_status.assert_not_called()


def test_update_practice_session_not_found_returns_404():
    """Test that updating a non-existent practice session returns HTTP 404"""
    # Test data
    user_id = "test_user_123"
    practice_session_id = "nonexistent_session"
    new_status = "paused"
    
    with patch('src.main.practice_session_repo') as mock_practice_repo:
        # Mock the practice session repo get method to return None (not found)
        mock_practice_repo.get = AsyncMock(return_value=None)
        mock_practice_repo.update_status = AsyncMock(return_value=None)
        
        # Make the API call to update status
        response = client.put(f'/practice-sessions/{practice_session_id}/status?status={new_status}&user_id={user_id}')
        
        # Assertions
        assert response.status_code == 404
        response_data = response.json()
        assert "not found" in response_data["detail"].lower()
        
        # Verify that update_status was not called
        mock_practice_repo.update_status.assert_not_called()