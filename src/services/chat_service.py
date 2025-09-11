from tools.chat import get_bot_response as get_bot_response_llm
from persistance.user_settings_repo import UserSettingsRepo

user_settings_repo = UserSettingsRepo()

async def get_bot_response(user_input: str, user_id: str) -> str:
    user_settings = await user_settings_repo.get(user_id)
    response_language = getattr(user_settings, "practice_language", None) or "english"
    return get_bot_response_llm(user_id, user_input, response_language)