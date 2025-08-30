from pydantic import BaseModel
from models import language
from models.language import Language

class UserSettings(BaseModel):
    user_id: str
    gender: str
    mother_tongue: Language
    practice_language: Language
