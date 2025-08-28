from persistance.users_repo import UsersRepo
from models.user import User


class UsersService:
    def __init__(self, users_repo: UsersRepo):
        self.users_repo = users_repo

    async def create_user(self, user: dict):
                # Set the id to be the same as the username
        user["id"] = user.get("username", "")
        
        user_obj = User(**user)
        
        # Check if user already exists
        existing_user = await self.users_repo.get(user_obj.username)
        if existing_user:
            raise UserExistsError(user["id"])
        
        await self.users_repo.create(user_obj)
        user.pop("password")
        return user

class UserExistsError(Exception):
    def __init__(self, username: str):
        self.username = username
        super().__init__(f"User {username} already exists")