from pydantic import BaseModel, ConfigDict
from models.language import Language

class UserSettings(BaseModel):
    model_config = ConfigDict(use_enum_values=True)

    user_id: str
    gender: str
    mother_tongue: Language
    practice_language: Language
