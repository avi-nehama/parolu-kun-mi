import os, logging, datetime
import boto3
from botocore.exceptions import ClientError
from persistance.repository_base import Repository
from models.user_settings import UserSettings

logger = logging.getLogger("app")

class UserSettingsRepo(Repository):
    def __init__(self):
        self.dynamodb = boto3.resource("dynamodb", region_name=os.getenv("AWS_REGION"))
        self.table = self.dynamodb.Table('user_settings')

    async def create(self, user_settings: UserSettings):
        """Create a new user settings record"""
        user_settings.created_at = datetime.datetime.now()
        user_settings.updated_at = datetime.datetime.now()
        self.table.put_item(Item=user_settings.model_dump())
        logger.info(f"User settings created for user: {user_settings.user_id}")

    async def get(self, user_id: str) -> UserSettings | None:
        """Get user settings by user ID"""
        resp = self.table.get_item(Key={"user_id": user_id})
        logger.info(f"User settings retrieved for user: {user_id}")
        if "Item" in resp:
            return UserSettings(**resp["Item"])
        return None

    async def update(self, user_settings: UserSettings):
        """Update existing user settings"""
        user_settings.updated_at = datetime.datetime.now()
        self.table.put_item(Item=user_settings.model_dump())
        logger.info(f"User settings updated for user: {user_settings.user_id}")

    async def delete(self, user_id: str):
        """Delete user settings by user ID"""
        self.table.delete_item(Key={"user_id": user_id})
        logger.info(f"User settings deleted for user: {user_id}")

