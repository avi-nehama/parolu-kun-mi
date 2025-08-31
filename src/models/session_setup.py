from pydantic import BaseModel, PrivateAttr

class SessionSetup(BaseModel):
    id: str
    level: str
    title: str
    description: str
    _system_prompt: str = PrivateAttr()
    starting_message_eng: str
    starting_message_ger: str

    def __init__(self, **data):
        super().__init__(**data)
        self._system_prompt = data.get("system_prompt", "")

    def get_system_prompt(self):
        return self._system_prompt

    def to_string(self):
        return f"SessionSetup(id={self.id}, level={self.level}, title={self.title}, description={self.description}, system_prompt={self._system_prompt})"