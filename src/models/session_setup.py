from pydantic import BaseModel, PrivateAttr

class SessionSetup(BaseModel):
    id: str
    level: str
    title: str
    description: str
    user_objective: str
    _system_prompt: str = PrivateAttr()
    vocabulary: list[dict]

    def __init__(self, **data):
        super().__init__(**data)
        self._system_prompt = data.get("system_prompt", "")

    def get_system_prompt(self):
        return self._system_prompt

    def to_string(self):
        return f"SessionSetup(id={self.id}, level={self.level}, title={self.title}"