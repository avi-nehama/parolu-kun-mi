from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate



model = init_chat_model("gpt-4o-mini", model_provider="openai")

import logging 

logger = logging.getLogger("app")

language = "German"

def get_bot_response(input: str) -> str:

    template = ChatPromptTemplate.from_messages([
        ("system", "You are a {language} language teacher and we are on the first lesson."),
        ("human", "{input}"),
    ])

    return template.invoke({"language":language, "input":input}).content 

