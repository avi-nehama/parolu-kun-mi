import os, logging
from datetime import datetime
import boto3
from botocore.exceptions import ClientError
from persistance.repository_base import Repository
from models.user import User

logger = logging.getLogger("app")

class UsersRepo(Repository):
    def __init__(self):
        self.dynamodb = boto3.resource("dynamodb", region_name=os.getenv("AWS_REGION"))
        self.table = self.dynamodb.Table('users')

    async def create(self, user: User):
        user.created_at = datetime.now().isoformat()
        user.updated_at = datetime.now().isoformat()
        self.table.put_item(Item=user.model_dump())

    async def get(self, user_id: str) -> User | None:
        resp = self.table.get_item(Key={"id": user_id})
        logger.info(f"User: {resp}")
        if "Item" in resp:
            return User(**resp["Item"])
        return None
    