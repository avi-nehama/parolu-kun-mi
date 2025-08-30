from persistance.user_settings_repo import UserSettingsRepo
from models.user_settings import UserSettings
from typing import Optional


class UserSettingsService:
    def __init__(self, user_settings_repo: UserSettingsRepo):
        self.user_settings_repo = user_settings_repo

    async def create_user_settings(self, user_id: str, mother_tongue: str, practice_language: str, gender: str = "not_specified") -> UserSettings:
        """Create new user settings"""
        user_settings = UserSettings(
            user_id=user_id,
            mother_tongue=mother_tongue.capitalize(),
            practice_language=practice_language.capitalize(),
            gender=gender
        )
        
        await self.user_settings_repo.create(user_settings)
        return user_settings

    async def get_user_settings(self, user_id: str) -> Optional[UserSettings]:
        """Get user settings by user ID"""
        return await self.user_settings_repo.get(user_id)

    async def update_user_settings(self, user_id: str, mother_tongue: str = None, practice_language: str = None, gender: str = None) -> UserSettings:
        """Update user settings"""
        existing_settings = await self.user_settings_repo.get(user_id)
        
        if not existing_settings:
            raise UserSettingsNotFoundError(user_id)
        
        # Update only provided fields
        if mother_tongue is not None:
            existing_settings.mother_tongue = mother_tongue
        if practice_language is not None:
            existing_settings.practice_language = practice_language
        if gender is not None:
            existing_settings.gender = gender
        
        await self.user_settings_repo.update(existing_settings)
        return existing_settings

    async def delete_user_settings(self, user_id: str):
        """Delete user settings"""
        await self.user_settings_repo.delete(user_id)

    async def get_or_create_user_settings(self, user_id: str, mother_tongue: str, practice_language: str, gender: str = "not_specified") -> UserSettings:
        """Get existing user settings or create new ones"""
        existing_settings = await self.user_settings_repo.get(user_id)
        
        if existing_settings:
            return existing_settings
        
        return await self.create_user_settings(user_id, mother_tongue, practice_language, gender)


class UserSettingsNotFoundError(Exception):
    def __init__(self, user_id: str):
        self.user_id = user_id
        super().__init__(f"User settings not found for user: {user_id}")