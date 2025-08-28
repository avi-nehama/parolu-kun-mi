from pydantic import BaseModel
from datetime import datetime

class Lesson(BaseModel):
    id: str
    user_id: str
    topic: str
    learned_phrases: list[str]
    created_at: datetime
