import os, logging
import boto3
from persistance.repository_base import Repository
from models.practice_session import PracticeSession

logger = logging.getLogger("app")

class PracticeSessionRepo(Repository):
    def __init__(self):
        self.dynamodb = boto3.resource("dynamodb", region_name=os.getenv("AWS_REGION"))
        self.table = self.dynamodb.Table('practice_sessions')

    async def create(self, practice_session: PracticeSession):
        """Create a new practice session record"""
        # Ensure datetime and Enum values are JSON-serializable for DynamoDB
        self.table.put_item(Item=practice_session.model_dump(mode="json"))
        logger.info(f"Practice session created with id: {practice_session.id}")

    async def get(self, practice_session_id: str) -> PracticeSession | None:
        """Get practice session by ID"""
        resp = self.table.get_item(Key={"id": practice_session_id})
        logger.info(f"Practice session retrieved for id: {practice_session_id}")
        if "Item" in resp:
            return PracticeSession(**resp["Item"])
        return None

    async def get_by_user_id(self, user_id: str) -> list[PracticeSession]:
        """Get all practice sessions for a specific user"""
        response = self.table.scan(
            FilterExpression=boto3.dynamodb.conditions.Attr('user_id').eq(user_id)
        )
        items = response.get('Items', [])
        return [PracticeSession(**item) for item in items]

    async def get_active_sessions_by_user(self, user_id: str) -> list[PracticeSession]:
        """Get all active (in_progress or paused) practice sessions for a user"""
        response = self.table.scan(
            FilterExpression=boto3.dynamodb.conditions.Attr('user_id').eq(user_id) & 
                           (boto3.dynamodb.conditions.Attr('status').eq('in_progress') | 
                            boto3.dynamodb.conditions.Attr('status').eq('paused'))
        )
        items = response.get('Items', [])
        return [PracticeSession(**item) for item in items]

    async def update_status(self, practice_session_id: str, status: str):
        """Update practice session status"""
        self.table.update_item(
            Key={"id": practice_session_id},
            UpdateExpression="SET #status = :status",
            ExpressionAttributeNames={"#status": "status"},
            ExpressionAttributeValues={":status": status}
        )
        logger.info(f"Practice session status updated to {status} for id: {practice_session_id}")

    async def delete(self, practice_session_id: str):
        """Delete practice session by ID"""
        self.table.delete_item(Key={"id": practice_session_id})
        logger.info(f"Practice session deleted for id: {practice_session_id}")
