from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage, SystemMessage


model = init_chat_model("gpt-4o-mini", model_provider="openai")

import logging 

logger = logging.getLogger("app")

def get_bot_response(input: str) -> str:
    messages = [
        SystemMessage(
            "You are a French language teacher and we are on the first lesson. "
            "Assume the user has very little knowledge of the French language"
            "Reply in French plus an english translation"
        ),
        HumanMessage(input),
    ]
    return model.invoke(messages).content 