from tools.chat import get_session_intro_llm_response, get_llm_response
from persistance.user_settings_repo import UserSettingsRepo
from persistance.practice_session_repo import PracticeSessionRepo
from persistance.session_setup_repo import SessionSetupRepo

import logging 

logger = logging.getLogger("app")

user_settings_repo = UserSettingsRepo()
practice_session_repo = PracticeSessionRepo()
session_setup_repo = SessionSetupRepo()

async def get_bot_response(user_id: str, session_id: str, user_input: str = None) -> str:
    
    if user_input is None or user_input == "":
        user_settings = await user_settings_repo.get(user_id)
        response_language = getattr(user_settings, "practice_language", None) or "english"

        practice_session = await practice_session_repo.get(user_id, session_id)
        session_setup = await session_setup_repo.get(practice_session.session_setup_id)

        return get_session_intro_llm_response(
            user_id=user_id, 
            user_input=user_input, 
            response_language=response_language, 
            system_prompt=session_setup.get_system_prompt()
        ) 
    else:
        return get_llm_response(
            user_id=user_id, 
            user_input=user_input
        )



