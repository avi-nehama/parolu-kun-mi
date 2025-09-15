import os, logging
import boto3
from persistance.repository_base import Repository
from models.session_setup import SessionSetup

logger = logging.getLogger("app")

class SessionSetupRepo(Repository):
    def __init__(self):
        self.dynamodb = boto3.resource("dynamodb", region_name=os.getenv("AWS_REGION"))
        self.table = self.dynamodb.Table('session_setups')

    async def create(self, session_setup: SessionSetup):
        """Create a new session setup record"""
        session_setup_json = session_setup.model_dump(mode="json")
        session_setup_json["system_prompt"] = session_setup.get_system_prompt()
        logger.info(f"Session setup json: {session_setup_json}")
        self.table.put_item(Item=session_setup_json)
        logger.info(f"Session setup created with id: {session_setup.id}")

    async def get(self, session_setup_id: str) -> SessionSetup | None:
        """Get session setup by ID"""
        resp = self.table.get_item(Key={"id": session_setup_id})
        logger.info(f"Session setup retrieved for id: {session_setup_id}")
        if "Item" in resp:
            return SessionSetup(**resp["Item"])
        return None

    async def get_by_level(self, level: str) -> list[SessionSetup]:
        """Get all session setups by level"""
        response = self.table.scan(
            FilterExpression=boto3.dynamodb.conditions.Attr('level').eq(level)
        )
        items = response.get('Items', [])
        return [SessionSetup(**item) for item in items]

    async def get_all(self) -> list[SessionSetup]:
        """Get all session setups"""
        response = self.table.scan()
        items = response.get('Items', [])
        return [SessionSetup(**item) for item in items]

