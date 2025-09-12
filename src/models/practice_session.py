from enum import Enum
from pydantic import BaseModel
from datetime import datetime

class PracticeSessionStatus(Enum):
    IN_PROGRESS = "in_progress"
    PAUSED = "paused"
    COMPLETED = "completed"
    
class PracticeSession(BaseModel):
    id: str
    user_id: str
    session_setup_id: str
    status: PracticeSessionStatus  
    created_at: datetime

    class Config:  
        use_enum_values = True