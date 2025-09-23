from persistance.practice_session_repo import PracticeSessionRepo
from models.practice_session import PracticeSession, PracticeSessionStatus
from users.users_repo import UsersRepo
from typing import Optional, List
import uuid
from datetime import datetime


class PracticeSessionService:
    def __init__(self, practice_session_repo: PracticeSessionRepo,users_repo: UsersRepo):
        self.practice_session_repo = practice_session_repo
        self.users_repo = users_repo

    async def create_practice_session(self, user_id: str, session_setup_id: str) -> PracticeSession:
        """Create a new practice session"""

        user = await self.users_repo.get(user_id)
        if not user:
            raise ValueError(f"User {user_id} not found")
        
        practice_session = PracticeSession(
            id=str(uuid.uuid4()),
            user_id=user_id,
            session_setup_id=session_setup_id,
            status=PracticeSessionStatus.IN_PROGRESS,
            created_at=datetime.now().isoformat()
        )
        
        await self.practice_session_repo.create(practice_session)
        return practice_session

    async def get_practice_session(self, user_id: str, practice_session_id: str) -> Optional[PracticeSession]:
        """Get practice session by user_id and ID"""
        return await self.practice_session_repo.get(user_id, practice_session_id)

    async def get_practice_sessions_by_user(self, user_id: str) -> List[PracticeSession]:
        """Get all practice sessions for a specific user"""
        return await self.practice_session_repo.get_by_user_id(user_id)

    async def get_active_practice_sessions_by_user(self, user_id: str) -> List[PracticeSession]:
        """Get all active practice sessions for a user"""
        return await self.practice_session_repo.get_active_sessions_by_user(user_id)

    async def update_practice_session_status(self, user_id: str, practice_session_id: str, status: str) -> PracticeSession:
        """Update practice session status"""
        # First, get the current practice session
        current_session = await self.practice_session_repo.get(user_id, practice_session_id)
        if not current_session:
            raise PracticeSessionNotFoundError(practice_session_id)
        
        # Check if the session is already completed
        if current_session.status == PracticeSessionStatus.COMPLETED:
            raise CompletedPracticeSessionModificationError(practice_session_id)
        
        # Validate status
        try:
            PracticeSessionStatus(status)
        except ValueError:
            raise InvalidPracticeSessionStatusError(status)
        
        await self.practice_session_repo.update_status(user_id, practice_session_id, status)
        return await self.practice_session_repo.get(user_id, practice_session_id)

    async def pause_practice_session(self, user_id: str, practice_session_id: str) -> PracticeSession:
        """Pause a practice session"""
        return await self.update_practice_session_status(user_id, practice_session_id, PracticeSessionStatus.PAUSED.value)

    async def resume_practice_session(self, user_id: str, practice_session_id: str) -> PracticeSession:
        """Resume a paused practice session"""
        return await self.update_practice_session_status(user_id, practice_session_id, PracticeSessionStatus.IN_PROGRESS.value)

    async def complete_practice_session(self, user_id: str, practice_session_id: str) -> PracticeSession:
        """Complete a practice session"""
        return await self.update_practice_session_status(user_id, practice_session_id, PracticeSessionStatus.COMPLETED.value)

    async def delete_practice_session(self, user_id: str, practice_session_id: str):
        """Delete practice session"""
        await self.practice_session_repo.delete(user_id, practice_session_id)

    async def get_or_create_active_session(self, user_id: str, session_setup_id: str) -> PracticeSession:
        """Get existing active session or create new one"""
        active_sessions = await self.practice_session_repo.get_active_sessions_by_user(user_id)
        
        # Check if there's already an active session for this setup
        for session in active_sessions:
            if session.session_setup_id == session_setup_id:
                return session
        
        # Create new session if none exists
        return await self.create_practice_session(user_id, session_setup_id)


class InvalidPracticeSessionStatusError(Exception):
    def __init__(self, status: str):
        self.status = status
        super().__init__(f"Invalid practice session status: {status}")


class PracticeSessionNotFoundError(Exception):
    def __init__(self, practice_session_id: str):
        self.practice_session_id = practice_session_id
        super().__init__(f"Practice session not found with id: {practice_session_id}")


class CompletedPracticeSessionModificationError(Exception):
    def __init__(self, practice_session_id: str):
        self.practice_session_id = practice_session_id
        super().__init__(f"Completed practice session {practice_session_id} cannot be modified")