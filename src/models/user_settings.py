from pydantic import BaseModel

class UserSettings(BaseModel):
    user_id: str
    gender: str
    mother_tongue: str
    practice_language: str
