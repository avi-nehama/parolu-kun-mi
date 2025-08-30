from pydantic import BaseModel

class SessionSetup(BaseModel):
    id: str
    level: str
    title: str
    description: str
    system_prompt: str